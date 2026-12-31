"""Fixed session worker, invoked only under the native isolation boundary."""
import hashlib
import json
import sys
from importlib.metadata import version


def main():
    from tokenizers import Tokenizer
    if version('tokenizers') != '0.21.4':
        raise ValueError
    tokenizers = []
    for path in sys.argv[1:]:
        tokenizer = Tokenizer.from_file(path)
        tokenizer.no_truncation()
        tokenizer.no_padding()
        if tokenizer.truncation is not None or tokenizer.padding is not None:
            raise ValueError
        tokenizers.append(tokenizer)
    print('{"ready":"0.21.4"}', flush=True)
    for line in sys.stdin.buffer:
        request = json.loads(line)
        pair_ids = 'pair_id_limit' in request
        if pair_ids:
            limit = request['pair_id_limit']
            if (request['role'] != 'reranker_pair' or type(request['text']) is not str or
                    type(request['pair']) is not str or type(limit) is not int or
                    not 1 <= limit <= 1280):
                raise ValueError
        inputs = json.dumps([request['text'], request['pair']], ensure_ascii=True,
                            separators=(',', ':')).encode()
        digest = hashlib.sha256(inputs).hexdigest()
        ids = tokenizers[request['artifact']].encode(
            request['text'], request['pair'], add_special_tokens=True).ids
        response = {key: request[key] for key in ('nonce', 'role', 'artifact')}
        response.update(count=len(ids), digest=digest, version='0.21.4')
        if pair_ids:
            if len(ids) > limit or any(type(x) is not int or not 0 <= x <= 2**31 - 1 for x in ids):
                raise ValueError
            response['ids'] = ids
        print(json.dumps(response, separators=(',', ':')), flush=True)


if __name__ == '__main__':
    try:
        main()
    except BaseException:
        sys.exit(1)
