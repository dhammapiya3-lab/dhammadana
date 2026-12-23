"""torch 없는 작업 공간에서 align.py 를 돌리기 위한 LaBSE 대신 꾸러미 (2026-12-13, DL-0064)
huggingface sentence-transformers/LaBSE 의 onnx/model.onnx + 2_Dense(tanh) + 정규화 — sentence-transformers 와 같은 무게·같은 계산.
준비: pip install --break-system-packages onnxruntime 'tokenizers<1' safetensors huggingface_hub   (tokenizers 1.0 은 enable_truncation 이 없어 멈춤 — 2026-12-24)
      HF_HUB_DISABLE_XET=1 python3 -c "from huggingface_hub import hf_hub_download as d; [d('sentence-transformers/LaBSE', f) for f in ['onnx/model.onnx','tokenizer.json','2_Dense/model.safetensors']]"
쓰기: PYTHONPATH=tools/parallel/onnx_st sh tools/parallel/run_dl0064.sh
"""
import glob, os, numpy as np, onnxruntime as ort
from tokenizers import Tokenizer
from safetensors.numpy import load_file
class SentenceTransformer:
    def __init__(self, name):
        snap = glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--sentence-transformers--LaBSE/snapshots/*'))[0]
        self.tok = Tokenizer.from_file(snap + '/tokenizer.json')
        self.tok.enable_truncation(256); self.tok.enable_padding()
        so = ort.SessionOptions(); so.intra_op_num_threads = 2
        self.sess = ort.InferenceSession(snap + '/onnx/model.onnx', so, providers=['CPUExecutionProvider'])
        self.inames = [i.name for i in self.sess.get_inputs()]
        d = load_file(snap + '/2_Dense/model.safetensors')
        self.W = d['linear.weight']; self.b = d['linear.bias']
    def encode(self, xs, batch_size=64, normalize_embeddings=True, show_progress_bar=False, **k):
        out = []
        order = sorted(range(len(xs)), key=lambda i: len(xs[i]))
        res = [None] * len(xs)
        for s in range(0, len(xs), batch_size):
            idx = order[s:s + batch_size]
            enc = self.tok.encode_batch([xs[i] for i in idx])
            feed = {'input_ids': np.array([e.ids for e in enc], np.int64),
                    'attention_mask': np.array([e.attention_mask for e in enc], np.int64),
                    'token_type_ids': np.array([e.type_ids for e in enc], np.int64)}
            feed = {k2: v for k2, v in feed.items() if k2 in self.inames}
            h = self.sess.run(None, feed)[0][:, 0, :]
            v = np.tanh(h @ self.W.T + self.b)
            if normalize_embeddings: v = v / np.linalg.norm(v, axis=1, keepdims=True)
            for j, i in enumerate(idx): res[i] = v[j]
        return np.array(res, dtype=np.float32)
