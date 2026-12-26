from pathlib import Path

def main():
    here = Path(__file__).resolve()
    project_root = here.parents[1]
    data_path = project_root / "data" / "churn.csv"
    print("This file: ", here.name)
    print("Project folder: ", project_root.name)
    print("Data File Exists: ", data_path.exists())
    print("Running as main: ", __name__ == "__main__")
    

if __name__ == "__main__":
    main()