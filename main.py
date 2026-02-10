from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy.orm import Session
from database import Base,engine,sessionLocal
from models import products
from schemas import product_schema
from typing import List

import uvicorn

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post('/products/')
def upsert_products(request : List[product_schema], db : Session = Depends(get_db)):
    try:
        inserted, updated = 0, 0
        for product in request:
            db_product = db.query(products).filter(products.id == product.id).first()
            if db_product:  # If product exists, update fields
                # db_product.id = product.id
                db_product.thumbnail = product.thumbnail
                db_product.title = product.title
                db_product.description = product.description
                db_product.price = product.price
                updated += 1
            else:  # Else, insert new product
                new_product = products(**product.dict())
                db.add(new_product)
                inserted += 1
        db.commit()
        return {"inserted": inserted, "updated": updated}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

# Fetch all products
@app.get('/products/', response_model=List[product_schema])
def get_products(db : Session = Depends(get_db)):
    return db.query(products).all()

# Updating the individual product 
@app.put('/product/{id}')
def update_product(id : int,request : product_schema, db : Session = Depends(get_db)):
    try:
        item = db.query(products).filter(products.id == id).first()

        item.thumbnail = request.thumbnail
        item.title = request.title
        item.description = request.description
        item.price = request.price

        db.commit()
        db.refresh(item)
        return{ "detail" : f"Product with ID {id} updated successfully !"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")



# Deleting the product

@app.delete('/product/{id}')
def del_product(id : int, db : Session = Depends(get_db)):
    try:
        item = db.query(products).filter(products.id == id).first()
        if not item:
            raise HTTPException(status_code=404, detail=f"Product details with id {id} not found")
        db.delete(item)
        db.commit()
        return {"detail": "product deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, port=8080)