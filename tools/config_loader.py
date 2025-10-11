import os
import tomllib

def load_adk_config():
    """Loads and returns configuration from adk.toml"""
    # Look for adk.toml in project root
    root_dir = os.path.dirname(os.path.dirname(__file__))
    adk_path = os.path.join(root_dir, "adk.toml")

    with open(adk_path, "rb") as f:
        config = tomllib.load(f)
    return config
