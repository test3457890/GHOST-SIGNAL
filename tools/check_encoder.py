"""Check standalone compiled specimen against the Python implementation."""
import subprocess, sys
from ghost_signal.case import transform
key=bytes(range(8))
data=bytes(range(32))
result=subprocess.run([sys.argv[1],key.hex()],input=data,capture_output=True,check=True)
assert result.stdout.strip().decode()==transform(data,key).hex()
print("Standalone encoder parity verified")
