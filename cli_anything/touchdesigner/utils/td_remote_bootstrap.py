"""TouchDesigner-side bootstrap for the CLI-Anything Web Server DAT bridge.

Paste this script into the TouchDesigner Textport, or paste the one-line
`exec(...)` wrapper emitted by `cli-anything-touchdesigner bootstrap --print`.
The bridge runs through TouchDesigner's Web Server DAT callback system so all
TouchDesigner OP access happens on TouchDesigner's main thread.
"""

import builtins as _builtins
import io
import json
import traceback
from contextlib import redirect_stdout

HOST = "127.0.0.1"
PORT = 9991


CALLBACK_SOURCE = r'''
import builtins as _builtins
import io
import json
import traceback
from contextlib import redirect_stdout


def _body_to_text(request):
    data = request.get('data', '')
    if data is None:
        data = request.get('body', '')
    if isinstance(data, bytes):
        return data.decode('utf-8')
    return str(data)


def _summary(operator):
    if operator is None:
        return None
    try:
        children = [child.path for child in operator.children]
    except Exception:
        children = []
    try:
        op_type = operator.OPType
    except Exception:
        op_type = type(operator).__name__
    return {
        'path': getattr(operator, 'path', ''),
        'name': getattr(operator, 'name', ''),
        'type': str(op_type),
        'children': children,
    }


def _resolve(path):
    operator = op(path)
    if operator is None:
        raise ValueError('Operator not found: {}'.format(path))
    return operator


def _op_class(op_type):
    cleaned = str(op_type).replace(' ', '').replace('_', '')
    aliases = {
        'NoiseTOP': 'noiseTOP',
        'LevelTOP': 'levelTOP',
        'NullTOP': 'nullTOP',
        'BlurTOP': 'blurTOP',
        'CompositeTOP': 'compositeTOP',
        'TransformTOP': 'transformTOP',
        'FeedbackTOP': 'feedbackTOP',
        'GLSLTOP': 'glslTOP',
        'TextDAT': 'textDAT',
        'TableDAT': 'tableDAT',
        'ConstantTOP': 'constantTOP',
        'MovieFileInTOP': 'moviefileinTOP',
        'OutTOP': 'outTOP',
        'ConstantCHOP': 'constantCHOP',
        'NullCHOP': 'nullCHOP',
        'MathCHOP': 'mathCHOP',
        'LfoCHOP': 'lfoCHOP',
        'BaseCOMP': 'baseCOMP',
        'ContainerCOMP': 'containerCOMP',
    }
    # parent.create() accepts operator-type strings in TouchDesigner callback
    # DATs, where OP classes such as nullTOP may not exist in globals().
    return aliases.get(cleaned, cleaned)


def _create(parent_path, op_type, name=None):
    parent = _resolve(parent_path)
    cls = _op_class(op_type)
    if name:
        try:
            return parent.create(cls, name)
        except TypeError:
            return parent.create(cls, name=name)
    return parent.create(cls)


def _set_parm(path, parm_name, value):
    operator = _resolve(path)
    parm = getattr(operator.par, parm_name, None)
    if parm is None:
        raise ValueError('Parameter not found: {} on {}'.format(parm_name, path))
    parm.val = value
    return parm.eval() if hasattr(parm, 'eval') else value


def _connect(source_path, target_path, input_index=0):
    source = _resolve(source_path)
    target = _resolve(target_path)
    target.inputConnectors[int(input_index)].connect(source)
    return {'source': source.path, 'target': target.path, 'input_index': int(input_index)}


def _handle(payload):
    action = payload.get('action') or payload.get('mode') or 'exec'
    if action == 'ping':
        try:
            project_path = project.path
        except Exception:
            project_path = ''
        return {
            'ok': True,
            'bridge': 'td-web-mainthread-v1',
            'touchdesigner': True,
            'project': project_path,
            'project1': _summary(op('/project1')),
        }
    if action == 'eval':
        value = _builtins.eval(payload.get('code', ''), globals(), globals())
        return {'ok': True, 'result': repr(value)}
    if action == 'exec':
        output = io.StringIO()
        with redirect_stdout(output):
            _builtins.exec(payload.get('code', ''), globals(), globals())
        return {'ok': True, 'stdout': output.getvalue()}
    if action == 'op_info':
        return {'ok': True, 'operator': _summary(_resolve(payload['path']))}
    if action == 'create_op':
        created = _create(payload.get('parent', '/project1'), payload['op_type'], payload.get('name'))
        return {'ok': True, 'operator': _summary(created)}
    if action == 'set_parm':
        actual = _set_parm(payload['path'], payload['parm'], payload.get('value'))
        return {'ok': True, 'operator': payload['path'], 'parm': payload['parm'], 'value': actual}
    if action == 'connect':
        data = _connect(payload['source'], payload['target'], payload.get('input_index', 0))
        return {'ok': True, **data}
    if action == 'save':
        save_path = payload.get('path')
        if save_path:
            project.save(save_path)
        else:
            project.save()
        return {'ok': True, 'path': save_path or project.path}
    raise ValueError('Unsupported action: {}'.format(action))


def onHTTPRequest(webServerDAT, request, response):
    try:
        payload = json.loads(_body_to_text(request) or '{}')
        data = _handle(payload)
    except Exception as exc:
        data = {'ok': False, 'error': str(exc), 'traceback': traceback.format_exc()}
    response['statusCode'] = 200
    response['statusReason'] = 'OK'
    response['Content-Type'] = 'application/json'
    response['data'] = json.dumps(data, ensure_ascii=False)
    return response


def onWebSocketOpen(webServerDAT, client, uri):
    return


def onWebSocketClose(webServerDAT, client):
    return


def onWebSocketReceiveText(webServerDAT, client, data):
    return


def onWebSocketReceiveBinary(webServerDAT, client, data):
    return


def onServerStart(webServerDAT):
    return


def onServerStop(webServerDAT):
    return
'''


root = op("/project1")
for name in ("ai_cli_webserver", "ai_cli_callbacks"):
    old = root.op(name)
    if old is not None:
        try:
            if hasattr(old.par, "active"):
                old.par.active = False
        except Exception:
            pass
        old.destroy()

callbacks = root.create(textDAT, "ai_cli_callbacks")
callbacks.text = CALLBACK_SOURCE

server = root.create(webserverDAT, "ai_cli_webserver")
server.par.port = PORT
server.par.callbacks = callbacks
server.par.active = True
try:
    server.par.restart.pulse()
except Exception:
    pass

print("TouchDesigner main-thread Web API listening on http://{}:{}".format(HOST, PORT))
