"""Single place where we connect to the TurboML platform."""
from config import get_config


def init_turboml():
    """Connect the TurboML SDK to your workspace and return the `turboml` module.

    Imported lazily so the rest of the code can be imported without the SDK installed.
    """
    import turboml as tb

    cfg = get_config()
    tb.init(backend_url=cfg.turboml_backend_url, api_key=cfg.turboml_api_key)
    return tb
