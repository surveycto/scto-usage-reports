#!/usr/bin/env python3
"""
Setup script for SurveyCTO Usage Report Generator
Creates a virtual environment and installs required dependencies
"""

import os
import sys
import subprocess
import platform

def print_step(message):
    """Print a step message with formatting."""
    print("\n" + "=" * 80)
    print(f"  {message}")
    print("=" * 80)

def run_command(command, error_message):
    """Run a shell command and handle errors."""
    try:
        subprocess.run(command, check=True)
        return True
    except subprocess.CalledProcessError:
        print(f"ERROR: {error_message}")
        return False
    except FileNotFoundError:
        print(f"ERROR: Could not find the required command. Make sure it's installed and in your PATH.")
        return False

def main():
    # Determine the virtual environment directory and activation script based on OS
    venv_dir = "venv-scto-usage-reports"
    is_windows = platform.system() == "Windows"
    activate_script = os.path.join(venv_dir, "Scripts", "activate") if is_windows else os.path.join(venv_dir, "bin", "activate")
    python_executable = os.path.join(venv_dir, "Scripts", "python") if is_windows else os.path.join(venv_dir, "bin", "python")

    # Check if virtual environment already exists
    if os.path.exists(venv_dir):
        print_step(f"Virtual environment '{venv_dir}' already exists")
        user_input = input("Do you want to recreate it? (y/n): ").strip().lower()
        if user_input == 'y':
            print_step(f"Removing existing virtual environment '{venv_dir}'")
            try:
                import shutil
                shutil.rmtree(venv_dir)
            except Exception as e:
                print(f"ERROR: Failed to remove existing virtual environment: {e}")
                return
        else:
            print_step("Using existing virtual environment")
            print(f"\nTo activate the virtual environment:")
            if is_windows:
                print(f"    {venv_dir}\\Scripts\\activate")
            else:
                print(f"    source {venv_dir}/bin/activate")
            return

    # Create virtual environment
    print_step("Creating virtual environment")
    if not run_command([sys.executable, "-m", "venv", venv_dir], 
                      "Failed to create virtual environment"):
        return

    # Install dependencies
    print_step("Installing required packages")
    pip_command = [python_executable, "-m", "pip", "install", "pandas", "openpyxl"]
    if not run_command(pip_command, "Failed to install required packages"):
        return

    # Success message and activation instructions
    print_step("Setup completed successfully!")
    print("\nThe virtual environment has been created and packages have been installed.")
    print("\nTo activate the virtual environment:")
    
    if is_windows:
        print(f"    {venv_dir}\\Scripts\\activate")
    else:
        print(f"    source {venv_dir}/bin/activate")
    
    print("\nAfter activation, you can run the script with:")
    print("    python scto-usage-reports.py")

if __name__ == "__main__":
    main()
