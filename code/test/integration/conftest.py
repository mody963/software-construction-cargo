import shutil # dit kan een volledige datamap kopieren. 
import subprocess # start afzonderlijke pytests 
import sys # zorgt dat je wel dezelfde python interperter en venv kan blijven gebruiken =
import time # controleerd of de api gereed is
import os 
from pathlib import Path # om makkelijker te werken met bestandspaden
from tempfile import TemporaryDirectory # dit maakt een tijdelijke map waar je de gekopeerde data in kan zetten die automatisch verwijdert na gebruik. 

import pytest # voor de fixture en test ondersteuning. 


@pytest.fixture # hiermee zeg je dat test_api() een herbruikbare fixture is.  hierdoor kan je het gebruiken voor de verschillende resources. omdat je het op de function gooit zorgt het voor hge isolatie. 
def test_api():
    code_path = Path(__file__).resolve().parents[2] # dit zorgt dat je geen absolute paden hoeft te gebruiken atm

    api_path = code_path / "api"
    original_data = code_path / "data"

    with TemporaryDirectory(prefix="cargohub_test_") as directory: # dit maakt de tijdelijke db aan 

        temp_path = Path(directory)
        test_data = temp_path / "data"
        port_file = temp_path / "port.txt"

        shutil.copytree(original_data, test_data) # hiermee kopieeren we nu de data van de volledige data map 

        # Configure and start an isolated API server
        server_code = f"""
import os
import socketserver

from pathlib import Path
from providers import data_provider, auth_provider

data_provider.ROOT_PATH = {str(test_data)!r} + os.sep
auth_provider.ROOT_PATH = {str(test_data)!r} + os.sep

data_provider.reset_pools()

from main import ApiRequestHandler

with socketserver.TCPServer(
    ("127.0.0.1", 0), ApiRequestHandler
) as server:

    Path({str(port_file)!r}).write_text(
        str(server.server_address[1])
    )

    server.serve_forever()
"""
        #  zit zorgt dat je nu dus de rootpath aanpast zodat het de alles vanuit de "nieuwe map" runt. omdat het namelijk bij de resources allemaal gebruik maakt van de ROOTHPATH in de dataprovider en authprovider
        # bij authprovider wordt dus ook gezorgd dat de tijdelijke api dezelfde gebruikers apikeys en authorisatie reges gebruikt. 

        # Start de API met coverage wanneer coverage actief is.
        command = [sys.executable]

        if os.getenv("COVERAGE_RUN"):
            command.extend([
                "-m", "coverage", "run",
                "--rcfile", str(api_path / ".coveragerc")
            ])

        server_file = temp_path / "test_server.py"
        server_file.write_text(server_code)

        command.append(str(server_file))

        process = subprocess.Popen(
            command,
            cwd=api_path,
            env={
                **os.environ,
                "PYTHONPATH": str(api_path)
            }
        )

        try:
            # Wait until the API is ready
            for _ in range(200):
                if process.poll() is not None:
                    pytest.fail("Test API failed to start")

                if port_file.exists():
                    port = port_file.read_text().strip()

                    if port.isdigit():
                        break

                time.sleep(0.1)

            else:
                pytest.fail("Test API startup timed out")

            # Provide the host to the integration test
            yield f"127.0.0.1:{port}"

        finally:
            # Stop the test API
            process.terminate()

            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()