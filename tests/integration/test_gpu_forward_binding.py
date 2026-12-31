"""Model-free coverage of the owned worker's per-forward preparation checks."""

from pathlib import Path
import subprocess
import sys

import pytest

from slaif_raggedized_helper import gpu_embedding_worker as parent
from slaif_raggedized_helper import gpu_worker_launch as launch
from slaif_raggedized_helper import gpu_worker_protocol as wire
from test_gpu_worker_launch import _prepared_fixture


@pytest.fixture
def owned_worker(tmp_path, monkeypatch):
    args, reservation = _prepared_fixture(tmp_path, monkeypatch)
    args['wire_policy'] = wire.Policy(calls=3)
    try:
        prepared = launch.prepare(**args)
        try:
            worker_fd = prepared._descriptors['worker']
            source = (Path(prepared._owner.directory) / 'worker.py').read_text()
            marker = 'if __name__ == "__main__":\n    sys.exit(main())'
            backend = '''
class ModelFreeBackend:
    def __init__(self, manifest, root, definition, tokenizer, inventory, lease, uuid):
        self.space = embedding_space.admit(manifest, root, definition, tokenizer, inventory)
        self._vocab = 20

    def forward_cls(self, rows):
        return [[float(row[0])] * 1024 for row in rows]

    def close(self):
        pass

gpu_embedding_backend.GPUEmbeddingBackend = ModelFreeBackend
'''
            assert source.count(marker) == 1
            script = tmp_path / 'model-free-worker.py'
            script.write_text(source.replace(marker, backend + '\n' + marker))
            script.chmod(0o400)
            original_init = subprocess.Popen.__init__
            with script.open('rb') as program:
                def start_model_free(process, argv, **kwargs):
                    argv = list(argv)
                    index = argv.index('/worker.py') - 1
                    assert argv[index] == f'/proc/self/fd/{worker_fd}'
                    argv[index] = f'/proc/self/fd/{program.fileno()}'
                    kwargs['pass_fds'] = tuple(program.fileno() if fd == worker_fd else fd
                                               for fd in kwargs['pass_fds'])
                    original_init(process, argv, **kwargs)

                with monkeypatch.context() as patch:
                    patch.setattr(subprocess.Popen, '__init__', start_model_free)
                    worker = parent.GPUEmbeddingWorker(prepared)
            try:
                yield worker, prepared, reservation
            finally:
                worker.close()
        finally:
            prepared.close()
    finally:
        reservation.close()


@pytest.mark.parametrize('change', [None, 'before', 'after'])
def test_owned_forward_binding(owned_worker, change):
    worker, prepared, reservation = owned_worker
    process = worker._process
    owner_key = id(prepared._owner)
    events = []
    config_reads = []
    original_profile = sys.getprofile()
    plan_id = prepared.plan_id
    revalidate = launch.PreparedLaunch.revalidate.__code__
    owned_read = parent._owned_read.__code__
    exchange = parent._Duplex.exchange.__code__
    check_reply = parent._check_reply.__code__

    def observe(frame, event, result):
        if event == 'call' and frame.f_code is revalidate:
            events.append('revalidate')
        elif event == 'return' and frame.f_code is owned_read:
            if frame.f_locals['path'] == 'config.json':
                events.append('config')
                config_reads.append((frame.f_locals['directory'], result))
        elif event == 'call' and frame.f_code is exchange:
            events.append('exchange')
        elif event == 'return' and frame.f_code is check_reply:
            events.append('reply')
            if change == 'after':
                prepared.plan_id = 'synthetic changed plan'

    artifact_fd = prepared._descriptors['artifacts']
    config = parent._owned_read('config.json', artifact_fd)
    if change == 'before':
        prepared.plan_id = 'synthetic changed plan'
    try:
        sys.setprofile(observe)
        if change is None:
            for value in (2, 3):
                assert worker.forward_cls([[value, 4]]).rows == ((float(value),) * 1024,)
        else:
            with pytest.raises(parent.WorkerRefused):
                worker.forward_cls([[2, 4]])
    finally:
        sys.setprofile(original_profile)
        prepared.plan_id = plan_id

    sequence = ['revalidate', 'config', 'revalidate', 'exchange', 'reply', 'revalidate']
    if change == 'before':
        assert events == ['revalidate']
        assert config_reads == []
    else:
        count = 2 if change is None else 1
        assert events == sequence * count
        assert config_reads == [(artifact_fd, config)] * count
    assert worker._calls == (2 if change is None else 0)
    if change is None:
        assert process.poll() is None
        worker.close()
    assert worker._state == 'closed'
    assert process.poll() is not None
    assert prepared._closed and not prepared.pending
    assert owner_key not in parent._retained
    reservation.assert_owned()
