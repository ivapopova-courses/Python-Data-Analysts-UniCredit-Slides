// The lectures shown on the public site, by number. A lecture not in the list is
// not built (no page, not in the search) and links to it are plain text.
// Lecture N is the lecture of session N (since 2026-12-13). Release a lecture on
// its session day:
// add its number, commit, push (trainer/tools/release-session.sh NN does it).
// `npm run dev` and TRAINER=1 builds show all lectures. See README.md,
// "Releasing a lecture".
export const released = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
