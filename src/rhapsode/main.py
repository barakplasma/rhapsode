import asyncio
import logging
import sys

from .architecture import Architecture
from .architecture_server import serve
from .config import Config
from .controller import load_kube, reconcile, run


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = Config()
    load_kube()
    # --once: a single pass, e.g. with OUTPUT_PATH=./config.yml for local testing
    if "--once" in sys.argv:
        asyncio.run(reconcile(cfg))
        return

    architecture = None
    if cfg.architecture_base_url:
        try:
            architecture = Architecture(cfg)
        except ValueError as err:
            logging.warning("architecture diagrams disabled: %s", err)
    if architecture is not None and architecture.sources:
        with serve(architecture):
            asyncio.run(run(cfg, architecture))
    else:
        asyncio.run(run(cfg))


if __name__ == "__main__":
    main()
