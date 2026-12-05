"""Configura el acceso inicial sin guardar credenciales predeterminadas."""
import argparse
import getpass
import os
import secrets
from pathlib import Path
from dotenv import dotenv_values, set_key


def main():
    parser = argparse.ArgumentParser(description="Configurar el administrador del CMS")
    parser.add_argument("--generate", action="store_true", help="Generar la contraseña y guardarla en .env")
    parser.add_argument("--change-password", action="store_true", help="Cambiar la contraseña existente")
    args = parser.parse_args()
    path = Path(__file__).resolve().parent / ".env"
    current = dotenv_values(path) if path.exists() else {}
    if current.get("ADMIN_KEY") and not args.change_password:
        print("La configuración ya existe; se conserva.")
        return
    if args.generate:
        password = secrets.token_urlsafe(32)
    else:
        password = getpass.getpass("Contraseña del administrador (mínimo 12 caracteres): ")
        if len(password) < 12:
            raise SystemExit("Usa al menos 12 caracteres.")
        if password != getpass.getpass("Confirma la contraseña: "):
            raise SystemExit("Las contraseñas no coinciden.")
    fd = os.open(path, os.O_CREAT | os.O_WRONLY, 0o600)
    os.close(fd)
    path.chmod(0o600)
    set_key(path, "ADMIN_KEY", password)
    print("Acceso configurado. La clave de administración está en ADMIN_KEY del archivo .env.")
    print("Reinicia la API si cambiaste la contraseña; las sesiones anteriores quedarán invalidadas.")


if __name__ == "__main__":
    main()
