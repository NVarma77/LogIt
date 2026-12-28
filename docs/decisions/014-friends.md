# 014: Friends: both people agree, and each pair is one row

Status: Accepted (2026-12-28)

## Context
The basics need profiles, a way to find people, and friends you can add and remove. Lists that only
friends can see come right after, so who counts as a friend has to be exact: anyone who's wrongly a
friend would see lists they shouldn't.

## Options
1. One row per pair: who asked, who they asked, and when it was accepted (empty until then).
2. Two rows per friendship, one in each direction, plus a separate table for requests.
3. One-way follows, with nothing to accept.

## Choice
Option 1, in its own app, `apps/friends`:
- **A request and a friendship are the same row.** Saying yes fills in the date.
- **The database allows one row per pair,** whoever asked, and no row with yourself.
- **Two actions.** Add asks someone, or says yes if they already asked you. Remove unfriends, says no, or
  takes back a request, and deletes the row each time.
- **Profiles are at `/@username/`,** and anyone can open one. They show the name, the username, and the
  lists that visitor could already open (`visible_to`, ADR 004). Never the email.
- **Finding someone takes their whole username.**
- For now, friends see the same lists as everyone else.

## Why
- **Both agree:** friends will see lists that strangers can't, so nobody should be able to make
  themselves your friend.
- **One row:** there can't be half a friendship, and nothing has to be copied when someone says yes.
  Tradeoff: looking up friends means checking both columns.
- **Adding doesn't check first.** The obvious way is to look for a row, then decide what to save, but the
  answer can change in between. Instead there are two steps with no "if": add a row unless the pair has
  one, then accept it if it's their request to you. Each case below was raced 400 times, with both
  presses at the same instant:

  | Pressed at the same instant | Look first, then save | LogIt |
  |---|---|---|
  | Both people ask | 400 error pages, nobody became friends | 400 friendships |
  | One person double-clicks "Add friend" | 400 error pages | 400 requests, no errors |
  | One accepts while the other takes it back | 205 friends anyway | 0 friends |

  The last one happens because Django's `save()` puts a row back if it was deleted in the meantime.
- **Two actions instead of five:** fewer addresses to protect, and pressing twice does no harm.
- **The whole username:** nobody can browse who's on LogIt. Tradeoff: you have to know it, so the Friends
  page shows yours, ready to share.
- **The "@" in the address:** a username can never clash with a page like `/friends/`.
- **Its own app:** it needs both accounts and lists, and this keeps everything about friends in one place.

## Rejected
- **Two rows:** simpler lookups, but the two have to be kept in step, and requests need another table.
- **Follows:** right for public feeds (Phase 3), but following someone doesn't mean they trust you.
- **Searching by part of a name:** easier to find people, but it lets anyone list everyone.

## Known limits
- Nothing tells you about a new request until you open the Friends page.
- There's no blocking: someone you turned down can ask again.
- Nothing limits how many people someone can ask. Rate limiting is already planned.
- When an account is deleted, someone else can sign up with that username, and old profile links would
  lead to them. Friendships don't carry over.

## At 100x scale
Measured with 100,000 people and a million rows: finding your friends takes 1.2 ms, and asking "are we
friends?" 0.8 ms. Finding them with one "or" instead of joining two lookups took 22.9 ms. The first thing
to fix would be looking up a username, 15 to 20 ms, which now happens on every profile visit. Searching
the lowercase name uses an index that's already there (ADR 002) and took 0.2 ms.
