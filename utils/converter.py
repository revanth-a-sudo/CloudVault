"""
CloudVault File Converter
Handles on-the-fly file format conversion during download
"""

import os
from io import BytesIO
from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader


class FileConverter:
    """Handles file format conversions"""
    
    @staticmethod
    def convert_image(file_content, from_format, to_format):
        """
        Convert image between formats (JPG, PNG, WebP, etc.)
        
        Args:
            file_content (bytes): Original image data
            from_format (str): Source format (e.g., 'png')
            to_format (str): Target format (e.g., 'jpg')
            
        Returns:
            bytes: Converted image data
        """
        try:
            # Open image from bytes
            img = Image.open(BytesIO(file_content))
            
            # Convert RGBA to RGB if saving as JPG
            if to_format.lower() in ['jpg', 'jpeg'] and img.mode in ['RGBA', 'LA', 'P']:
                # Create white background
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                if img.mode in ['RGBA', 'LA']:
                    background.paste(img, mask=img.split()[-1])  # Use alpha channel as mask
                img = background
            
            # Save to bytes
            output = BytesIO()
            # PIL expects 'JPEG', not 'JPG'
            save_format = to_format.upper()
            if save_format == 'JPG':
                save_format = 'JPEG'
            
            img.save(output, format=save_format)
            output.seek(0)
            
            return output.read()
        
        except Exception as e:
            print(f"❌ Image conversion error: {e}")
            raise
    
    
    @staticmethod
    def text_to_pdf(text_content):
        """
        Convert plain text to PDF
        
        Args:
            text_content (bytes): Text file content
            
        Returns:
            bytes: PDF file data
        """
        try:
            # Decode text
            text = text_content.decode('utf-8', errors='ignore')
            
            # Create PDF in memory
            output = BytesIO()
            pdf = canvas.Canvas(output, pagesize=letter)
            
            # Set up text
            pdf.setFont("Courier", 10)
            
            # Write text line by line
            y_position = 750  # Start from top
            for line in text.split('\n'):
                if y_position < 50:  # New page if needed
                    pdf.showPage()
                    pdf.setFont("Courier", 10)
                    y_position = 750
                
                # Truncate long lines
                line = line[:100] if len(line) > 100 else line
                pdf.drawString(50, y_position, line)
                y_position -= 15
            
            pdf.save()
            output.seek(0)
            
            return output.read()
        
        except Exception as e:
            print(f"❌ Text to PDF conversion error: {e}")
            raise
    
    
    @staticmethod
    def image_to_pdf(image_content, image_format):
        """
        Convert image to PDF
        
        Args:
            image_content (bytes): Image data
            image_format (str): Image format (jpg, png, etc.)
            
        Returns:
            bytes: PDF file data
        """
        try:
            # Open image
            img = Image.open(BytesIO(image_content))
            
            # Convert to RGB if needed
            if img.mode in ['RGBA', 'LA', 'P']:
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                if img.mode in ['RGBA', 'LA']:
                    background.paste(img, mask=img.split()[-1])
                img = background
            
            # Create PDF
            output = BytesIO()
            pdf = canvas.Canvas(output, pagesize=letter)
            
            # Get image dimensions
            img_width, img_height = img.size
            
            # Calculate scaling to fit page
            page_width, page_height = letter
            scale = min(page_width / img_width, page_height / img_height) * 0.9
            
            # Draw image centered
            x = (page_width - img_width * scale) / 2
            y = (page_height - img_height * scale) / 2
            
            # Save image to BytesIO for reportlab
            img_bytes = BytesIO()
            img.save(img_bytes, format='PNG')
            img_bytes.seek(0)
            
            # Convert image to reportlab format
            img_reader = ImageReader(img_bytes)
            pdf.drawImage(img_reader, x, y, 
                         width=img_width * scale, 
                         height=img_height * scale)
            
            pdf.save()
            output.seek(0)
            
            return output.read()
        
        except Exception as e:
            print(f"❌ Image to PDF conversion error: {e}")
            raise
    
    
    @staticmethod
    def get_supported_conversions(filename):
        """
        Get list of supported conversion formats for a file
        
        Args:
            filename (str): Original filename
            
        Returns:
            list: Available conversion formats
        """
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        
        conversions = {
            # Images
            'png': ['jpg', 'jpeg', 'webp', 'pdf'],
            'jpg': ['png', 'webp', 'pdf'],
            'jpeg': ['png', 'webp', 'pdf'],
            'webp': ['png', 'jpg', 'pdf'],
            'gif': ['png', 'jpg', 'pdf'],
            'bmp': ['png', 'jpg', 'pdf'],
            
            # Text
            'txt': ['pdf'],
            'md': ['pdf'],
            'log': ['pdf'],
        }
        
        return conversions.get(ext, [])


def convert_file(file_content, original_filename, target_format):
    """
    Main conversion function
    
    Args:
        file_content (bytes): Original file data
        original_filename (str): Original file name
        target_format (str): Desired output format
        
    Returns:
        tuple: (converted_content, new_filename)
    """
    converter = FileConverter()
    original_ext = original_filename.lower().split('.')[-1] if '.' in original_filename else ''
    base_name = '.'.join(original_filename.split('.')[:-1]) if '.' in original_filename else original_filename
    
    try:
        # Image conversions
        if original_ext in ['png', 'jpg', 'jpeg', 'webp', 'gif', 'bmp']:
            if target_format in ['jpg', 'jpeg', 'png', 'webp']:
                converted = converter.convert_image(file_content, original_ext, target_format)
                new_filename = f"{base_name}.{target_format}"
                return converted, new_filename
            elif target_format == 'pdf':
                converted = converter.image_to_pdf(file_content, original_ext)
                new_filename = f"{base_name}.pdf"
                return converted, new_filename
        
        # Text to PDF
        elif original_ext in ['txt', 'md', 'log'] and target_format == 'pdf':
            converted = converter.text_to_pdf(file_content)
            new_filename = f"{base_name}.pdf"
            return converted, new_filename
        
        # No conversion available
        print(f"⚠️  No conversion available from {original_ext} to {target_format}")
        return file_content, original_filename
    
    except Exception as e:
        print(f"❌ Conversion failed: {e}")
        # Return original on error
        return file_content, original_filename


# Test function
if __name__ == "__main__":
    print("CloudVault File Converter - Test Mode")
    
    # Test supported conversions
    test_files = ['image.png', 'photo.jpg', 'notes.txt', 'data.xlsx']
    
    converter = FileConverter()
    for filename in test_files:
        formats = converter.get_supported_conversions(filename)
        print(f"{filename} → {formats}")
