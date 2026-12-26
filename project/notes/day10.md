# Day 10 — Project Structure and Config

## Why is repeated code in many scripts dangerous?
Because you may write it correct many times, but not every time.
You will mess up a spot for sure. You fix a bug in one script and
forget the other copy. One module, one place, one fix.

## What is the job of each of the five modules?
The package is `src/churn_platform/`. The `__init__.py` file marks
the folder as a Python package.
- `config.py`: holds the configuration — data path, seed, feature
  names, label name. Settings live in one place.
- `data.py`: loads the data and splits it into train, validation,
  and test.
- `features.py`: builds the preprocessor (scaler + one-hot encoder)
  and combines it with a classifier into a pipeline.
- `evaluate.py`: evaluates the model after training and returns
  the metrics dictionary.
- `train.py`: joins everything together — load, split, train,
  evaluate, print the results.

## Why is DATA_PATH built from __file__?
So the path works from any folder and always points to the same
file. A hard-coded relative path breaks when you run the code from
another folder. That is a real problem.

## What does if __name__ == "__main__": do?
It runs main() only when the file is run directly. When another
file imports the module, main() does not run, so importing does
not train a model.

## What does PYTHONPATH=src do?
It tells Python to also look inside the src/ folder when searching
for packages, so Python can find churn_platform.
