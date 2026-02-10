from pydantic import BaseModel,ConfigDict

class product_schema(BaseModel):
    id : int
    thumbnail : str
    title : str
    description : str
    price : float

    model_config = ConfigDict(extra="ignore")  # ignores extra fields