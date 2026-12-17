"""Optional CPU detectors. Only prepare() contacts a network service."""
from bisect import bisect_right
import hashlib
import math
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

# The pinned configs use class 0 for human and class 1 for AI.
MODELS = {
    'en': ('tmr', 'onnx-community/tmr-ai-text-detector-ONNX',
           'b9aa251e5bcda7e429fcc936767d921435945b60', 'onnx/model_quantized.onnx',
           'a1ff8a917090467375ceaf47667459e431217d5691df463c57b7194624f3ff79',
           '1f33749d010b4d63908e5c174c341622cb45039dd73a139dcd95bd74cc7e304b'),
    'fr': ('mmbert', 'alexis974/detecteur-ia-fr',
           'd0de1a6b784671d31dc726dc0b782f604a8bca63', 'onnx/model_q4.onnx',
           'ebaf5ba75ec6d5d776c5b3666888c24062fdc157cf273be5d66ba8906a249f32',
           '609d8f4c067cd3950f88594c5a802616cea245823836ef5848ee4fc40aab5b6f'),
}


def assets(language, cache):
    name, repo, revision, weights, model_hash, tokenizer_hash = MODELS[language]
    base = f'https://huggingface.co/{repo}/resolve/{revision}/'
    for extension, remote, digest in [('json', 'tokenizer.json', tokenizer_hash),
                                       ('onnx', weights, model_hash)]:
        yield cache / f'{name}.{extension}', base + remote + '?download=true', digest


def verify(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('Detector file failed SHA-256 verification. Run --prepare again.')


def prepare(language, cache):
    cache.mkdir(parents=True, exist_ok=True)
    for path, url, expected in assets(language, cache):
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == expected:
            continue
        with urlopen(url, timeout=120) as response:
            data = response.read()
        verify(data, expected)
        with NamedTemporaryFile(dir=cache, delete=False) as tmp:
            tmp.write(data)
        Path(tmp.name).replace(path)


def load(language, cache):
    for path, _, expected in assets(language, cache):
        if not path.is_file():
            raise ValueError(f'Missing {path}. Run --prepare first.')
        data = path.read_bytes()
        verify(data, expected)
        yield data


def windows(tokenizer, paragraphs):
    """Balance the final window without discarding the end of the article."""
    starts, text = [], ''
    for _, paragraph in paragraphs:
        starts.append(len(text))
        text += paragraph + '\n'
    tokenizer.no_padding()
    tokenizer.no_truncation()
    count = len(tokenizer.encode(text, add_special_tokens=False).ids)
    if count < 128:
        return
    special = tokenizer.num_special_tokens_to_add(False)
    parts = math.ceil(count / (512 - special))
    tokenizer.enable_truncation(max_length=math.ceil(count / parts) + special)
    first = tokenizer.encode(text)
    for window in [first, *first.overflowing]:
        positions = [begin for begin, end in window.offsets if end > begin]
        lines = [paragraphs[bisect_right(starts, pos) - 1][0]
                 for pos in (positions[0], positions[-1])]
        yield lines, window.ids, len(window.ids) - special


def detect(paragraphs, language, cache):
    import numpy as np
    import onnxruntime as ort
    import tokenizers

    _, repo, revision, *_ = MODELS[language]
    result = dict(model=repo, revision=revision, runtime=ort.__version__,
                  tokenizer=tokenizers.__version__, windows=[])
    vocab, weights = load(language, cache)
    tokenizer = tokenizers.Tokenizer.from_str(vocab.decode('utf8'))
    session = None
    for lines, ids, count in windows(tokenizer, paragraphs):
        if session is None:
            options = ort.SessionOptions()
            options.intra_op_num_threads = 2
            session = ort.InferenceSession(weights, options, providers=['CPUExecutionProvider'])
        batch = np.array([ids], dtype=np.int64)
        output, = session.run(['logits'], {'input_ids': batch, 'attention_mask': np.ones_like(batch)})
        if output.shape != (1, 2) or not np.isfinite(output).all():
            raise ValueError('Unexpected detector output')
        human, ai = map(float, output[0])
        result['windows'].append(dict(lines=lines, tokens=count, ai_minus_human=round(ai - human, 4)))
    result['status'] = 'scanned' if result['windows'] else 'insufficient_text'
    return result
