# Day 11: Data Validation

1. What is a data contract?
   A data contract is an agreement about the shape of the data.
   The data producer promises the data follows a schema:
   these columns, these types, these allowed values.
   My code promises to check the schema and stop if it is broken.

2. Why is silent failure worse than loud failure?
   With silent failure, the model keeps training on wrong data
   and gives numbers that look fine.
   The problem explodes in your face later, when it is expensive.
   Loud failure stops immediately with a clear message.

3. Why does validation run inside load_data()?
   load_data is where data enters the system, before anything
   else uses it. If validation lives there, nobody can forget
   the check. Every caller gets checked data.

4. Why check columns before ranges?
   The range check needs the column to exist.
   If a column is missing, checking its range gives a confusing
   error instead of a clear "Missing columns" message.

5. One bad example my contract catches, and one it does not:
   Catches: contract_type = "weekly" is not an allowed value,
   so validation stops it.
   Does not catch: tenure_months = 70 when the real value is 7.
   The column exists, the type is numeric, and 70 is inside
   the allowed range, so it passes. The contract checks the
   shape of the data, not whether the values are true.
