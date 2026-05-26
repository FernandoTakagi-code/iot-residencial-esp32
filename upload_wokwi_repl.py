import argparse
import pathlib
import sys
import time

import serial


def read_some(port, seconds=0.4):
    end = time.time() + seconds
    data = bytearray()
    while time.time() < end:
        chunk = port.read(4096)
        if chunk:
            data.extend(chunk)
            end = time.time() + 0.15
    return bytes(data)


def wait_for(port, marker, timeout=8):
    end = time.time() + timeout
    data = bytearray()
    while time.time() < end:
        chunk = port.read(1)
        if chunk:
            data.extend(chunk)
            if marker in data:
                return bytes(data)
    raise RuntimeError("timeout esperando {!r}; recebido: {!r}".format(marker, bytes(data[-300:])))


def enter_prompt(port):
    data = bytearray()
    end = time.time() + 12
    while time.time() < end:
        port.write(b"\r")
        chunk = read_some(port, 0.5)
        if chunk:
            data.extend(chunk)
            if b">>>" in data:
                return

    port.write(b"\x03\x03\r")
    data.extend(read_some(port, 1.0))
    if b">>>" not in data:
        raise RuntimeError("nao encontrei o prompt >>>; recebido: {!r}".format(bytes(data[-500:])))


def paste_exec(port, code):
    port.write(b"\x05")
    wait_for(port, b"paste mode", timeout=5)
    port.write(code.encode("utf-8"))
    port.write(b"\x04")
    out = wait_for(port, b">>>", timeout=20)
    if b"Traceback" in out:
        raise RuntimeError(out.decode("utf-8", "replace"))


def upload_file(port, source, target):
    data = pathlib.Path(source).read_bytes()
    lines = ["f = open({!r}, 'wb')\n".format(target)]
    for offset in range(0, len(data), 512):
        chunk = data[offset : offset + 512]
        lines.append("f.write({!r})\n".format(chunk))
    lines.append("f.close()\n")
    paste_exec(port, "".join(lines))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=4000)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()

    url = "rfc2217://localhost:{}".format(args.port)
    print("Conectando em {}...".format(url))
    with serial.serial_for_url(url, baudrate=115200, timeout=0.2) as port:
        enter_prompt(port)
        print("Enviando ssd1306.py...")
        upload_file(port, "ssd1306.py", "ssd1306.py")
        print("Enviando main.py...")
        upload_file(port, "main.py", "main.py")
        print("Arquivos enviados.")
        if args.run:
            print("Executando main.py...")
            paste_exec(port, "exec(open('main.py').read())\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Erro no upload:", exc, file=sys.stderr)
        sys.exit(1)
