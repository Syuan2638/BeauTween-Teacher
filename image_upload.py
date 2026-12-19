"""共用圖片驗證、方向修正及相對路徑儲存。"""
from pathlib import Path
from uuid import uuid4
from io import BytesIO
from PIL import Image, ImageOps, UnidentifiedImageError
HEIF_AVAILABLE=False
import database as db
FORMATS=['jpg','jpeg','png','webp','heic','heif']
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HEIF_AVAILABLE=True
except ImportError:
    pass

def decode(raw):
    try:
        if not raw: raise ValueError('圖片是空檔案，請重新選擇。')
        if len(raw)>200*1024*1024: raise ValueError('圖片超過 200 MB')
        with Image.open(BytesIO(raw)) as im:
            if im.width*im.height>40_000_000: raise ValueError('圖片尺寸過大，請先縮小')
            im=ImageOps.exif_transpose(im).convert('RGBA')
            im.thumbnail((1200,1200))
            bg=Image.new('RGB',im.size,'#FEF8F3'); bg.paste(im,mask=im.getchannel('A'))
            return bg
    except ValueError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as e:
        raise ValueError('圖片像素過多，請先縮小。') from e
    except UnidentifiedImageError as e:
        if not HEIF_AVAILABLE and raw[4:8]==b'ftyp':
            raise ValueError('可能是 HEIC/HEIF 圖片，請安裝 pillow-heif 或轉成 JPG。') from e
        raise ValueError('無法辨識圖片格式，請使用完整的 JPG、PNG、WEBP 或 HEIC 照片。') from e
    except Exception as e:
        raise ValueError('圖片解碼失敗，檔案可能損壞，請重新匯出或轉成 JPG。') from e

def save(up,old='',folder='items'):
    if not up:
        if old and Path(old).is_absolute():
            try:return Path(old).relative_to(db.ROOT).as_posix()
            except ValueError:raise ValueError('舊圖片不在專案內，請重新上傳。')
        return old
    if folder not in ('items','outfits'):raise ValueError('圖片分類錯誤')
    im=decode(up.getvalue()); p=Path('images')/folder/(uuid4().hex+'.jpg')
    dest=db.ROOT/p; dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix('.tmp')
    try:
        im.save(tmp,format='JPEG',quality=90);tmp.replace(dest)
    except OSError as e:
        raise ValueError('圖片無法寫入，請確認資料夾寫入權限及磁碟空間。') from e
    finally:
        tmp.unlink(missing_ok=True)
    return p.as_posix()
