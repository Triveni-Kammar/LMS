import cloudinary
import cloudinary.uploader
from fastapi import UploadFile
from .config import settings
import os
from datetime import datetime

# Configure Cloudinary
cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET
)

async def upload_image(file: UploadFile, folder: str = "lms"):
    """
    Upload image to Cloudinary
    """
    try:
        # Read file content
        contents = await file.read()
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{folder}/{timestamp}_{file.filename}"
        
        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            contents,
            public_id=filename,
            folder=folder,
            resource_type="image",
            overwrite=True
        )
        
        return {
            "url": result['secure_url'],
            "public_id": result['public_id'],
            "width": result.get('width'),
            "height": result.get('height'),
            "format": result.get('format')
        }
        
    except Exception as e:
        raise Exception(f"Failed to upload image: {str(e)}")
    
    finally:
        await file.close()

async def upload_video(file: UploadFile, folder: str = "lms"):
    """
    Upload video to Cloudinary
    """
    try:
        # Read file content
        contents = await file.read()
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{folder}/{timestamp}_{file.filename}"
        
        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            contents,
            public_id=filename,
            folder=folder,
            resource_type="video",
            overwrite=True,
            chunk_size=6000000  # 6MB chunks for large files
        )
        
        # Get video duration
        duration = result.get('duration', 0)
        
        return {
            "url": result['secure_url'],
            "public_id": result['public_id'],
            "duration": int(duration),
            "format": result.get('format')
        }
        
    except Exception as e:
        raise Exception(f"Failed to upload video: {str(e)}")
    
    finally:
        await file.close()

async def upload_file(file: UploadFile, folder: str = "lms"):
    """
    Upload any file to Cloudinary
    """
    try:
        # Read file content
        contents = await file.read()
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{folder}/{timestamp}_{file.filename}"
        
        # Determine resource type
        content_type = file.content_type or ""
        if content_type.startswith("image"):
            resource_type = "image"
        elif content_type.startswith("video"):
            resource_type = "video"
        else:
            resource_type = "raw"
        
        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            contents,
            public_id=filename,
            folder=folder,
            resource_type=resource_type,
            overwrite=True
        )
        
        return {
            "url": result['secure_url'],
            "public_id": result['public_id'],
            "resource_type": resource_type
        }
        
    except Exception as e:
        raise Exception(f"Failed to upload file: {str(e)}")
    
    finally:
        await file.close()

def delete_file(public_id: str):
    """
    Delete file from Cloudinary
    """
    try:
        result = cloudinary.uploader.destroy(public_id)
        return result
    except Exception as e:
        raise Exception(f"Failed to delete file: {str(e)}")