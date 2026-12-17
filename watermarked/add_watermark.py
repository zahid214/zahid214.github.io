# import io
# import os
# from pathlib import Path
# from PIL import Image, ImageDraw, ImageFont
# from pypdf import PdfReader, PdfWriter
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import Color

# def watermark_image(input_path, output_path, text, opacity=90):
#     """Applies a diagonal text watermark to PNG, JPG, or JPEG images."""
#     # Prevent Pillow decompression bomb errors on very large high-res images
#     Image.MAX_IMAGE_PIXELS = None 

#     with Image.open(input_path).convert("RGBA") as base:
#         width, height = base.size

#         # Create a transparent overlay slightly larger than the diagonal so rotation doesn't clip text
#         diag = int((width**2 + height**2) ** 0.5)
#         txt_layer = Image.new("RGBA", (diag, diag), (255, 255, 255, 0))
#         draw = ImageDraw.Draw(txt_layer)

#         # Scale font size proportionally to image width
#         font_size = max(20, int(width * 0.06))
#         try:
#             font = ImageFont.truetype("arial.ttf", font_size)
#         except IOError:
#             font = ImageFont.load_default()

#         # Center text on the oversized transparent canvas
#         bbox = draw.textbbox((0, 0), text, font=font)
#         text_w = bbox[2] - bbox[0]
#         text_h = bbox[3] - bbox[1]
#         x = (diag - text_w) / 2
#         y = (diag - text_h) / 2

#         # Draw gray text with transparency (opacity: 0 to 255)
#         draw.text((x, y), text, fill=(128, 128, 128, opacity), font=font)

#         # Rotate 45 degrees and crop back to original image dimensions
#         rotated = txt_layer.rotate(45, resample=Image.Resampling.BICUBIC)
#         crop_x = (diag - width) // 2
#         crop_y = (diag - height) // 2
#         cropped_watermark = rotated.crop((crop_x, crop_y, crop_x + width, crop_y + height))

#         # Composite watermark onto original image
#         watermarked = Image.alpha_composite(base, cropped_watermark)

#         # Convert back to RGB if saving as JPG/JPEG
#         if output_path.suffix.lower() in [".jpg", ".jpeg"]:
#             watermarked = watermarked.convert("RGB")
#             watermarked.save(output_path, quality=95)
#         else:
#             watermarked.save(output_path)

# def create_pdf_watermark_page(text, page_width, page_height):
#     """Generates a single-page PDF watermark matching the target page's exact dimensions."""
#     packet = io.BytesIO()
#     c = canvas.Canvas(packet, pagesize=(page_width, page_height))
#     font_size = max(20, int(page_width * 0.06))
#     c.setFont("Helvetica-Bold", font_size)
#     c.setFillColor(Color(0.5, 0.5, 0.5, alpha=0.3))
#     c.saveState()
#     c.translate(page_width / 2, page_height / 2)
#     c.rotate(45)
#     c.drawCentredString(0, 0, text)
#     c.restoreState()
#     c.save()
#     packet.seek(0)
#     return PdfReader(packet).pages[0]

# def watermark_pdf(input_path, output_path, text):
#     writer = PdfWriter(clone_from=input_path)
#     for page in writer.pages:
#         # Match watermark size to each individual PDF page (handles mixed A4/Letter sizes)
#         w = float(page.mediabox.width)
#         h = float(page.mediabox.height)
#         wm_page = create_pdf_watermark_page(text, w, h)
#         page.merge_page(wm_page)
#     with open(output_path, "wb") as f:
#         writer.write(f)


# def process_folder(input_folder, output_folder, watermark_text):
#     """Processes all supported images and PDFs inside a folder."""
#     in_dir = Path(input_folder)
#     out_dir = Path(output_folder)
#     out_dir.mkdir(parents=True, exist_ok=True)

#     image_exts = {".png", ".jpg", ".jpeg"}

#     for file_path in in_dir.iterdir():
#         if not file_path.is_file():
#             continue

#         ext = file_path.suffix.lower()
#         out_path = out_dir / file_path.name

#         if ext in image_exts:
#             watermark_image(file_path, out_path, watermark_text)
#             print(f" Watermarked: {file_path.name}")
#         elif ext == ".pdf":
#             watermark_pdf(file_path, out_path, watermark_text)
#             print(f"[PDF]   Watermarked: {file_path.name}")
import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color

def watermark_image(input_path, output_path, text, opacity=90):
    """Applies a 2x2 tiled diagonal text watermark (4 times) to PNG/JPG images."""
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(input_path).convert("RGBA") as base:
        width, height = base.size
        # Create an oversized transparent canvas to prevent clipping when rotated
        diag = int((width**2 + height**2) ** 0.5)
        txt_layer = Image.new("RGBA", (diag, diag), (255, 255, 255, 0))
        draw = ImageDraw.Draw(txt_layer)
        # Slightly smaller font size so all 4 tiles fit cleanly
        font_size = max(16, int(width * 0.04))
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except IOError:
            font = ImageFont.load_default()
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        # Calculate offsets for 4 positions (top-left, top-right, bottom-left, bottom-right)
        center_x, center_y = diag / 2, diag / 2
        offset_x = width * 0.25
        offset_y = height * 0.25
        positions = [
            (center_x - offset_x, center_y - offset_y),
            (center_x + offset_x, center_y - offset_y),
            (center_x - offset_x, center_y + offset_y),
            (center_x + offset_x, center_y + offset_y),
        ]
        for px, py in positions:
            draw.text(
                (px - text_w / 2, py - text_h / 2),
                text,
                fill=(128, 128, 128, opacity),
                font=font,
            )
        # Rotate 45 degrees and crop back to original image dimensions
        rotated = txt_layer.rotate(45, resample=Image.Resampling.BICUBIC)
        crop_x = (diag - width) // 2
        crop_y = (diag - height) // 2
        cropped_watermark = rotated.crop((crop_x, crop_y, crop_x + width, crop_y + height))
        watermarked = Image.alpha_composite(base, cropped_watermark)
        if output_path.suffix.lower() in [".jpg", ".jpeg"]:
            watermarked = watermarked.convert("RGB")
            watermarked.save(output_path, quality=95)
        else:
            watermarked.save(output_path)

def create_pdf_watermark_page(text, page_width, page_height):
    """Generates a single-page PDF watermark with 4 diagonal tiles (2x2 grid)."""
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(page_width, page_height))
    font_size = max(16, int(page_width * 0.04))
    c.setFont("Helvetica-Bold", font_size)
    c.setFillColor(Color(0.5, 0.5, 0.5, alpha=0.3))
    # 4 quadrant centers: (25%, 25%), (75%, 25%), (25%, 75%), (75%, 75%)
    positions = [
        (page_width * 0.25, page_height * 0.25),
        (page_width * 0.75, page_height * 0.25),
        (page_width * 0.25, page_height * 0.75),
        (page_width * 0.75, page_height * 0.75),
    ]
    for x, y in positions:
        c.saveState()
        c.translate(x, y)
        c.rotate(45)
        c.drawCentredString(0, 0, text)
        c.restoreState()
    c.save()
    packet.seek(0)
    return PdfReader(packet).pages[0]

def watermark_pdf(input_path, output_path, text):
    """Applies the 4-tile diagonal watermark to every page of a PDF."""
    reader = PdfReader(input_path, strict=False)
    writer = PdfWriter(clone_from=reader)
    for page in writer.pages:
        w = float(page.mediabox.width)
        h = float(page.mediabox.height)
        wm_page = create_pdf_watermark_page(text, w, h)
        page.merge_page(wm_page)
    with open(output_path, "wb") as f:
        writer.write(f)


def process_folder(input_folder, output_folder, watermark_text):
    """Processes all supported images and PDFs inside a folder."""
    in_dir = Path(input_folder)
    out_dir = Path(output_folder)
    out_dir.mkdir(parents=True, exist_ok=True)
    image_exts = {".png", ".jpg", ".jpeg"}
    for file_path in in_dir.iterdir():
        if not file_path.is_file():
            continue
        ext = file_path.suffix.lower()
        out_path = out_dir / file_path.name
        if ext in image_exts:
            watermark_image(file_path, out_path, watermark_text)
            print(f" Watermarked: {file_path.name}")
        elif ext == ".pdf":
            watermark_pdf(file_path, out_path, watermark_text)
            print(f"[PDF]   Watermarked: {file_path.name}")

if __name__ == "__main__":
    # Update these folder paths (use raw strings r"..." on Windows)
    INPUT_DIR = r"E:\docs\AcademicPostdocRALecturer\portfolio\zahid214.github.io\ev"
    OUTPUT_DIR = r"E:\docs\AcademicPostdocRALecturer\portfolio\zahid214.github.io\watermarked\img"
    WATERMARK_TEXT = "CONFIDENTIAL - Portfolio Only"

    process_folder(INPUT_DIR, OUTPUT_DIR, WATERMARK_TEXT)
