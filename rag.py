import ast
import pathlib
from google.cloud import aiplatform
from vertexai.language_models import TextEmbeddingModel
import numpy as np


class RAGManager:
    def __init__(self, project_id, location="us-central1"):
        aiplatform.init(project=project_id, location=location)
        self.model = TextEmbeddingModel.from_pretrained("text-embedding-004")
        self.index = []

    def build_index(self, directory=".", pattern="**/*.py"):
        """Traverses the codebase and uses AST to chunk code with batching."""
        if self.index:
            return  # Already indexed

        files = list(pathlib.Path(directory).rglob(pattern))
        all_chunks = []

        # Collect all chunks first
        for file_path in files:
            # Skip virtual environment and hidden folders
            if any(part.startswith('.') or 'env' in part for part in file_path.parts):
                continue

            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    source = f.read()
                    tree = ast.parse(source)
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                            chunk_text = ast.get_source_segment(source, node)
                            if chunk_text:
                                all_chunks.append({
                                    "path": str(file_path),
                                    "name": node.name,
                                    "content": chunk_text
                                })
            except Exception as e:
                print(f"Error parsing {file_path}: {e}")

        # Batch embed chunks
        batch_size = 250
        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i:i + batch_size]
            texts = [c['content'] for c in batch]

            try:
                embeddings = self.model.get_embeddings(texts)
                for j, emb in enumerate(embeddings):
                    self.index.append({
                        "vector": np.array(emb.values),
                        "path": batch[j]['path'],
                        "name": batch[j]['name'],
                        "content": batch[j]['content']
                    })
            except Exception as e:
                print(f"Embedding batch error: {e}")

    def _get_vector(self, text):
        embeddings = self.model.get_embeddings([text])
        return np.array(embeddings[0].values)

    def query(self, task, top_k=3):
        if not self.index:
            return []
        query_vec = self._get_vector(task)
        scored = []
        for item in self.index:
            sim = np.dot(query_vec, item["vector"]) / (
                np.linalg.norm(query_vec) * np.linalg.norm(item["vector"])
            )
            scored.append((sim, item))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [c[1] for c in scored[:top_k]]

    def format_context(self, chunks):
        return "\n\n".join([f"File: {c['path']} (Node: {c['name']})\n{c['content']}" for c in chunks])
