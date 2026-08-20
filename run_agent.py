import subprocess
import sys


def run_step(command):
    """Run a project step and stop if it fails."""

    print("\n" + "=" * 60)
    print(f"RUNNING: {' '.join(command)}")
    print("=" * 60)

    result = subprocess.run(command)

    if result.returncode != 0:
        print(
            f"\nStep failed with exit code {result.returncode}."
        )
        sys.exit(result.returncode)


def main():
    python = sys.executable

    # 1. Rebuild daily business metrics from raw Olist data
    run_step([
        python,
        "build_metrics.py"
    ])

    # 2. Run anomaly detection, AI analysis, email alert,
    #    and alert logging
    run_step([
        python,
        "src/main.py"
    ])

    print("\n" + "=" * 60)
    print("AI ANOMALY AGENT COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()