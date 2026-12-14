from unittest.mock import Mock, patch
import pytest
from ai_plugins import Counts, enrich, ENDPOINTS
from ai_plugins.example_plugin import density


def test_bounds():
    with pytest.raises(ValueError):
        Counts('raw',2)
    with pytest.raises(TypeError):
        enrich({'name':'private'})
    assert enrich(Counts(10,5), density).startswith('2.00')
    assert '10' in enrich(Counts(10,5))


@pytest.mark.parametrize('provider', ENDPOINTS)
def test_protocol(provider):
    url,key = ENDPOINTS[provider]
    stub = Mock(return_value={'message':{'content':'ok'}, 'choices':[{'message':{'content':'ok'}}], 'content':[{'text':'ok'}]})
    if key:
        with pytest.raises(PermissionError):
            enrich(Counts(2,1),provider,transport=stub)
        stub.assert_not_called()
    with patch.dict('os.environ',{'TRACE_MODEL':'demo',key or 'LOCAL':'dummy'},clear=True):
        assert enrich(Counts(2,1),provider,allow_cloud=True,transport=stub) == 'ok'
    target,headers,body = stub.call_args.args
    assert target == url
    assert bool(headers) == bool(key)
    assert '"paths": 2' in body['messages'][0]['content']
