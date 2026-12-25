# Stage 03-B-2 — Study Answer & Explanation v0.4.2.2

- Bottom bar: 이전문제 / 정답 확인 / 해설 확인 / 다음문제. Boundary navigation buttons are omitted.
- Grading records the attempt and shows correct/incorrect and correct choice only. Explanation opens separately after grading, and can be closed.
- Explanation visibility and drafts are retained per question during the session. A new session resets them; existing browser records are unchanged.
- Core terminology remains available before grading. No change to API, DB, admin or Worker.
- Run `node --experimental-strip-types --test web/tests/study-navigation.test.mjs` from Auditor.
- Docker and Kubernetes startup commands remain unchanged; web image tag is 0.4.2.2.
- Preview still uses six sample questions; full build and browser integration are not verified here.
