import copy
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from flask import request, has_request_context

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DATABASE_NAME = "puntoventa"

class TenantCollection:
    def __init__(self, collection):
        self._collection = collection

    def _get_tenant_filter(self, filter_doc=None):
        f = copy.deepcopy(dict(filter_doc)) if filter_doc else {}
        if has_request_context():
            if hasattr(request, 'user') and request.user and 'empresa_id' in request.user:
                f['empresa_id'] = request.user['empresa_id']
        return f
        
    def _inject_tenant(self, doc):
        d = copy.deepcopy(dict(doc))
        if has_request_context():
            if hasattr(request, 'user') and request.user and 'empresa_id' in request.user:
                d['empresa_id'] = request.user['empresa_id']
        return d

    def find(self, filter=None, *args, **kwargs):
        return self._collection.find(self._get_tenant_filter(filter), *args, **kwargs)

    def find_one(self, filter=None, *args, **kwargs):
        return self._collection.find_one(self._get_tenant_filter(filter), *args, **kwargs)

    def insert_one(self, document, *args, **kwargs):
        return self._collection.insert_one(self._inject_tenant(document), *args, **kwargs)

    def insert_many(self, documents, *args, **kwargs):
        docs = [self._inject_tenant(d) for d in documents]
        return self._collection.insert_many(docs, *args, **kwargs)

    def update_one(self, filter, update, *args, **kwargs):
        return self._collection.update_one(self._get_tenant_filter(filter), update, *args, **kwargs)

    def update_many(self, filter, update, *args, **kwargs):
        return self._collection.update_many(self._get_tenant_filter(filter), update, *args, **kwargs)

    def delete_one(self, filter, *args, **kwargs):
        return self._collection.delete_one(self._get_tenant_filter(filter), *args, **kwargs)

    def delete_many(self, filter, *args, **kwargs):
        return self._collection.delete_many(self._get_tenant_filter(filter), *args, **kwargs)
        
    def aggregate(self, pipeline, *args, **kwargs):
        new_pipeline = copy.deepcopy(pipeline) if pipeline else []
        match = self._get_tenant_filter()
        if match:
            new_pipeline.insert(0, {"$match": match})
        return self._collection.aggregate(new_pipeline, *args, **kwargs)
        
    def count_documents(self, filter, *args, **kwargs):
        return self._collection.count_documents(self._get_tenant_filter(filter), *args, **kwargs)
        
    def __getattr__(self, name):
        return getattr(self._collection, name)

class TenantDB:
    def __init__(self, db):
        self._db = db
        
    def __getitem__(self, name):
        return TenantCollection(self._db[name])
        
    def __getattr__(self, name):
        return getattr(self._db, name)

try:
    client = MongoClient(MONGO_URI)
    _real_db = client[DATABASE_NAME]
    db = TenantDB(_real_db)
    print("Conexión a MongoDB exitosa (Tenant-Aware).")
except Exception as e:
    print(f"Error conectando a MongoDB: {e}")
    db = None
