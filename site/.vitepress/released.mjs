// The lectures shown on the public site, by number. A lecture not in the list is
// not built (no page, not in the search) and links to it are plain text.
// The order is not always 1, 2, 3, ...: since 2026-12-05 the pandas lectures
// (13 - 15) come before lectures 9 - 12. Release a lecture on its session day:
// add its number, commit, push (trainer/tools/release-session.sh NN does it).
// `npm run dev` and TRAINER=1 builds show all lectures. See README.md,
// "Releasing a lecture".
export const released = [1, 2, 3, 4, 5, 6, 7, 13, 14]
