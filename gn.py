from app.db import engine
from sqlalchemy.schema import CreateTable
from app.models import *

for table in Base.metadata.sorted_tables:
    print(CreateTable(table))