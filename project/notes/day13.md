
# Day 13: Model Registry

1. What is the difference between a run and a model version?
   A run is history: this training happened, with these
   settings and these metrics.
   A model version is a saved copy of a model in the registry,
   with a fixed number. Versions never change.
   A new version is not always better. Registration saves it;
   promotion decides if it becomes the chosen model.

2. What does the champion alias do?
   champion is a pointer to the currently chosen version,
   the stable working one.
   Code loads churn-model@champion, not a version number.
   Promotion and rollback only move the pointer.

3. Why write promotion criteria before seeing candidate scores?
   If I see the scores first, I may move the border so the
   candidate passes. Criteria written first make the decision
   mechanical and honest: clear the minimums and beat the
   champion, or no promotion.

4. Why use validation metrics for promotion, not test metrics?
   Validation is for choosing. Test is for one final check.
   If I choose with the test set, the test set becomes
   validation, and I have no honest final check left.

5. How is rollback like redeploying a previous container image?
   The old version still exists and never changed.
   Rollback moves the champion alias back to it,
   like redeploying the previous image.
   No retraining, no editing. Only the pointer moves.
