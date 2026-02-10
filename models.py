from sqlalchemy import Integer, String, Column,JSON,Float
from database import Base

class products(Base):

    __tablename__ = 'products'
    id = Column(Integer, primary_key=True, index=True)
    thumbnail = Column(String)
    title = Column(String, index=True)
    description = Column(String,index = True)
    price = Column(Float, index=True)
