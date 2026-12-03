from fastapi import FastAPI

app = FastAPI(title="CargoHub API V2")


@app.get("/")
def root():
    return {"message": "CargoHub API V2 is running"}