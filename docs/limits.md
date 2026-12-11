# Limits

QA Touch's API does not expose everything its interface shows. These are the
parts that matter for a pytest run, found by running this plugin against a live
instance.

- **Test plans are read only.** A run can be created and reported into, but a
  plan cannot be created, linked to cases, or built from a run: those endpoints
  answer 404.
- **Test suites are unreachable.** A case carries a `TestSuites` field, but no
  API route reads or writes it.
- **No case edit, and no case-to-release link.** `testCase/edit`,
  `testCase/update` and `testCase/linkMilestone` all answer 404.
- **A run's cases are fixed when it is created.** There is no call that adds a
  case to an existing run, so the filter or the case list has to be right first.
- **A push can be accepted and dropped.** A result for a case that is not in the
  run comes back as HTTP 200. pyqatouch reads the run back and raises when the
  cases it pushed are not there, which is why a mismatch fails the session
  rather than passing quietly.

The full list, including the parts that only affect the client, is on the
[pyqatouch limits page](https://mohamedraslan.github.io/pyqatouch/limits/).
