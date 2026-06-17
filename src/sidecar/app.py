from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForMaskedLM, AutoTokenizer
import torch
import os

app = FastAPI()

# Load models on GPU if available
device = "cuda" if torch.cuda.is_available() else "cpu"

print(f"Loading E5 model on {device}...")
# Use local cache if possible or download
e5_model = SentenceTransformer('intfloat/multilingual-e5-small', device=device)

print(f"Loading SPLADE model on {device}...")
splade_id = 'naver/splade_v2_distil'
token = os.getenv("HF_TOKEN")
splade_tokenizer = AutoTokenizer.from_pretrained(splade_id, token=token)
splade_model = AutoModelForMaskedLM.from_pretrained(
    splade_id, 
    token=token, 
    revision="refs/pr/1", 
    use_safetensors=True
).to(device)

class TextRequest(BaseModel):
    text: str

@app.get("/health")
async def health():
    return {"status": "healthy", "device": device}

@app.post("/encode/dense")
async def encode_dense(request: TextRequest):
    try:
        # E5 prefixing
        input_text = f"query: {request.text}"
        embedding = e5_model.encode(input_text).tolist()
        return {"embedding": embedding}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/encode/sparse")
async def encode_sparse(request: TextRequest):
    try:
        tokens = splade_tokenizer(request.text, return_tensors='pt').to(device)
        with torch.no_grad():
            output = splade_model(**tokens)
        
        # SPLADE max-pooling logic (Log-Relu)
        vec = torch.max(
            torch.log(1 + torch.relu(output.logits)) * tokens.attention_mask.unsqueeze(-1), 
            dim=1
        )[0].squeeze()
        
        # Return non-zero indices and values for sparse representation
        indices = vec.nonzero().squeeze().cpu().tolist()
        weights = vec[vec != 0].cpu().tolist()
        
        # If it's a single token, indices/weights might be scalars, ensure they are lists
        if isinstance(indices, int): indices = [indices]
        if isinstance(weights, float): weights = [weights]
        
        return {"indices": indices, "weights": weights}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
