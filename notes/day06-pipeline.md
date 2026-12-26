Day 6 — Preprocessing and Pipeline

Preprocessing prepares the data before it enters the model. We use a scaler for numeric columns and OneHotEncoder for contract_type.

The scaler uses this formula:

scaled value = (value - average) / spread

It puts numeric columns on a similar scale, so a column does not dominate only because its numbers are bigger. This makes the comparison fairer.

OneHotEncoder turns contract_type into three number columns: month_to_month, one_year, and two_year. It is like three light switches. For each customer, only the switch for their contract type is ON (1), and the other two are OFF (0).

ColumnTransformer tells the preprocessing flow which columns get which step. The numeric columns get the scaler, and contract_type gets OneHotEncoder. It joins these preprocessing steps into one object.

Finally, the Pipeline puts the preprocessing object and the model into one object. When we call fit, the training data first goes through preprocessing, then the processed data is passed to the model so it can train. When we call predict on X_val, the validation data goes through the same preprocessing path before the model makes its prediction.