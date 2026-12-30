import hashlib, json, sys, types
from pathlib import Path
from credencialab.audit import inspect, compare


def test_no_sdk_reports_unchecked(tmp_path, monkeypatch):
    p=tmp_path/'sample.bin'; p.write_bytes(b'plain data')
    monkeypatch.setitem(sys.modules,'c2pa',None)
    got=inspect(p)
    assert got['presence']=='not_checked'
    assert got['integrity']=='not_checked'
    assert got['signer_trust']=='not_checked'
    assert got['sha256']==hashlib.sha256(b'plain data').hexdigest()
    assert 'verdadero' in got['meaning']


def test_sdk_success_keeps_trust_unknown(tmp_path, monkeypatch):
    p=tmp_path/'signed.jpg'; p.write_bytes(b'x')
    monkeypatch.setitem(sys.modules,'c2pa',types.SimpleNamespace(Reader=lambda path: types.SimpleNamespace(json=lambda: json.dumps({'active_manifest':'m1','manifests':{'m1':{'assertions':[{'label':'test'}]} }}),get_validation_state=lambda:'Valid',get_validation_results=lambda:{})))
    got=inspect(p)
    assert got['presence']=='present' and got['integrity']=='valid'
    assert got['signer_trust']=='unknown' and got['claims'][0]['label']=='test'


def test_sdk_error_does_not_assert_absence(tmp_path, monkeypatch):
    p=tmp_path/'bad.dat'; p.write_bytes(b'x')
    def fail(_): raise ValueError('unreadable')
    monkeypatch.setitem(sys.modules,'c2pa',types.SimpleNamespace(Reader=fail))
    got=inspect(p)
    assert got['presence']=='unknown' and got['integrity']=='invalid_or_unreadable'
    assert got['validation']=='reader_error'


def test_compare_is_hash_description(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules,'c2pa',None)
    a=tmp_path/'a'; b=tmp_path/'b'; a.write_bytes(b'same'); b.write_bytes(b'same')
    assert compare(a,b)['byte_identical'] is True
    b.write_bytes(b'changed')
    assert compare(a,b)['byte_identical'] is False
