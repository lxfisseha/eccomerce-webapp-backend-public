from sqlmodel import Session
from fastapi import UploadFile , HTTPException
from pathlib import Path
import shutil

from db_models.models import Shop
from schemas.shop import ShopUpdate, ShopCreate

def setup_shop(shop_data: ShopCreate, shop_logo: UploadFile, session: Session) -> Shop:
    if not shop_logo.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid image file")
    if shop_logo.size > 100 * 1024:  
        raise HTTPException(status_code=400, detail="Image file too large")

    save_dir = Path("uploads")
    save_dir.mkdir(parents=True, exist_ok=True)
    file_path = save_dir / shop_logo.filename

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(shop_logo.file, buffer)

    new_shop = Shop.model_validate(shop_data, update={'shop_logo': str(file_path.resolve())})
    session.add(new_shop)
    session.commit()
    session.refresh(new_shop)
    return new_shop

def remove_shop_info(shop_id: int, session: Session) -> None:
    shop = session.get(Shop, shop_id)
    if not shop:
        return
    if shop:
        session.delete(shop)
        session.commit()

def clear_shop_info(session)-> None:
    session.query(Shop).delete()
    session.commit()
    
def update_shop_info(shop_id: int, shop_data: ShopUpdate, session: Session, shop_logo: UploadFile|None = None) -> Shop | None:
    shop = session.get(Shop, shop_id)
    if not shop:
        return 
    
    if shop_logo:
        if not shop_logo.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Invalid image file")
        if shop_logo.size > 100 * 1024:  
            raise HTTPException(status_code=400, detail="Image file too large")

        save_dir = Path("uploads")
        save_dir.mkdir(parents=True, exist_ok=True)
        file_path = save_dir / shop_logo.filename

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(shop_logo.file, buffer)
        
        shop.shop_logo = str(file_path.resolve())
    
    shop_data_dict = shop_data.model_dump(exclude_unset=True, exclude_none=True)

    for key, value in shop_data_dict.items():
        setattr(shop, key, value)
    
    session.add(shop)
    session.commit()
    session.refresh(shop)
    return shop

def get_shop_info(shop_id: int, session: Session ) -> Shop | None:
    return session.get(Shop, shop_id)   
