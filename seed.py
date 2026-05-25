"""
Seed the database with realistic engineering blog posts and comments.
Run: python seed.py
"""

from app.database import SessionLocal, engine
from app import models

models.Base.metadata.create_all(bind=engine)

POSTS = [
    {
        "title": "Migrating our monolith to microservices — what we learned the hard way",
        "author": "alice@example.com",
        "body": """Two years ago we made the call to break up our six-year-old Django monolith into microservices. The business case was clear: our deploy cycle had stretched to four hours, a bug in the billing module could take down the whole product, and five teams were constantly stepping on each other in the same repo. What wasn't clear was how brutally difficult the migration would actually be.

The first mistake was trying to carve along technical lines rather than domain boundaries. We split by layer — a "data service," an "API service," a "background jobs service" — and ended up with the worst of both worlds: a distributed monolith that had all the operational complexity of microservices with none of the team autonomy benefits. Every feature still required coordinating deploys across three repos.

We course-corrected by reading Eric Evans' Domain-Driven Design (yes, in 2023) and rebuilding the seam map around business capabilities: billing, identity, content, and notifications. Once we stopped thinking about code and started thinking about ownership, the right boundaries became obvious. The rule we landed on: if two teams need to deploy together more than once a week, they shouldn't be separate services yet.

The other lesson nobody warns you about is the data. Moving behavior is relatively easy; moving data is a multi-month project. We used the strangler fig pattern and ran dual writes for three months before we could cut the read path over. Any team considering this migration should budget at least twice as long as they think for the data layer, and invest in contract testing between services before they write a single Dockerfile.""",
        "comments": [
            {
                "author": "bob@example.com",
                "body": "We went through almost exactly the same thing at my previous company. The 'distributed monolith' phase was painful — we called it the 'worst of both worlds' internally too. Strangler fig saved us but the dual-write period was nerve-wracking. Did you end up using any tooling to verify write parity, or was it purely log comparison?",
            },
            {
                "author": "carol@example.com",
                "body": "Great post. The domain boundary point is so important and so often skipped. One thing we found: event storming workshops with the whole team (not just engineers) were the fastest way to surface the right boundaries. Product managers and support folks know where the real seams are.",
            },
            {
                "author": "dave@example.com",
                "body": "Have you tried using Temporal or a similar workflow engine for the cross-service orchestration? We migrated a similar monolith and Temporal made the long-running business processes much easier to manage than trying to coordinate via message queues alone.",
            },
            {
                "author": "eve@example.com",
                "body": "The data migration timeline estimate resonates hard. We told leadership 'three months' and it was eleven. Contract testing with Pact saved us from about a dozen production incidents during the cutover. Can't recommend it enough.",
            },
        ],
    },
    {
        "title": "Zero-downtime deployments with feature flags",
        "author": "bob@example.com",
        "body": """Before we had feature flags, every deployment was a prayer. You'd merge, kick off the pipeline, watch metrics for twenty minutes, and hope. A bad release meant a rollback that took another fifteen minutes and left you scrambling to explain to customers why the app went sideways at 2pm on a Tuesday.

Our before state was simple but brittle: code merged to main triggered a deploy to production. If the feature was risky, we'd schedule it for 11pm on a Friday (terrible idea, which everyone knows and still everyone does). The rollback story was 'revert the commit and hope the deploy finishes before the pager wakes someone up.'

The transformation started with LaunchDarkly, though we've since moved to a self-hosted Flagsmith instance to cut costs. The key insight was separating deployment from release. Now code ships continuously — we deploy ten to fifteen times a day — but features turn on for specific user segments first: internal users, then beta customers, then 5% of production, then full rollout. A flag flip that goes wrong is a flag flip back; no deploy required, rollback in under a second.

The discipline this requires is underrated. Every feature that touches UI or business logic gets a flag. We have a naming convention, a flag lifecycle policy (flags older than 90 days get a cleanup ticket automatically), and a weekly review. The technical debt of dead flags is real — we once found seventeen flags that had been 'on for everyone' for over a year and nobody wanted to be the person who cleaned them up. Build the cleanup habit from day one.""",
        "comments": [
            {
                "author": "alice@example.com",
                "body": "The 11pm Friday deploy culture is so universal it's almost funny. We broke that habit by making the deploy pipeline fast enough that nobody felt they needed a big window — if you can roll back in 30 seconds, you stop being afraid of daytime deploys.",
            },
            {
                "author": "carol@example.com",
                "body": "Great post, one thing we found with Flagsmith: make sure you set up flag evaluation caching in the SDK if your traffic is high. We had a rough incident early on where every request was hitting the Flagsmith API and our p99 latency spiked when Flagsmith had a brief slowdown.",
            },
            {
                "author": "dave@example.com",
                "body": "How do you handle database migrations with this setup? That's always the part that breaks zero-downtime for us — schema changes that are incompatible with the old code version running in parallel during a rolling deploy.",
            },
            {
                "author": "frank@example.com",
                "body": "The flag debt problem is real. We automated it by having CI fail if a flag's creation date in the flag service is more than 60 days old and the flag evaluates to 100% on for all users. Forces the cleanup rather than leaving it as a 'nice to have.'",
            },
        ],
    },
    {
        "title": "How we cut our CI pipeline from 18 minutes to 4",
        "author": "carol@example.com",
        "body": """Eighteen minutes. That was how long every engineer on our team spent staring at a progress bar before they could merge. At peak it was thirty engineers pushing multiple times a day — we were burning something like nine engineering hours a day just waiting for CI. That's a full-time engineer's output, gone.

The audit we ran was embarrassing. Our test suite wasn't 18 minutes of necessary work — it was 18 minutes of sequential work that could have been parallelized. We were running unit tests, integration tests, end-to-end tests, linting, type checking, and security scans all in a single linear chain. Step one failing still meant you waited for step one to finish before you knew about it.

The first win was fail-fast ordering. Move the fastest checks first: lint and type-check finish in 45 seconds; if they fail, abort everything else immediately. This alone knocked 3 minutes off the average failed pipeline. Next was parallelization: unit tests, integration tests, and e2e tests now run in separate jobs simultaneously. Our test runner (pytest with pytest-xdist) shards the test suite across 4 workers per job.

The biggest single improvement was caching. We were reinstalling 847 Python packages on every run because we weren't caching the virtualenv correctly. Adding a proper cache key based on the hash of requirements.txt dropped install time from 4 minutes to 12 seconds on cache hits. Docker layer caching for our integration test containers gave us another 2 minutes back. The final pipeline: lint (45s) → parallel [unit tests (90s), integration tests (2m), e2e (3m)] → build (45s). Total: 4 minutes, with the bottleneck being e2e. We're working on sharding those next.""",
        "comments": [
            {
                "author": "alice@example.com",
                "body": "The caching point is where most teams leave the biggest gains on the table. We had an almost identical situation — virtualenv reinstall every run — and fixing the cache key strategy was worth more than all our parallelization work combined.",
            },
            {
                "author": "bob@example.com",
                "body": "Have you tried pytest-split for the e2e sharding? It uses historical test timing data to split the suite into equal-duration buckets rather than just splitting by count, which gives much better parallelization efficiency when test durations are uneven.",
            },
            {
                "author": "dave@example.com",
                "body": "We went through this exercise last quarter. One thing that isn't obvious: profile your test suite before you parallelize it. We discovered 3 tests that were each taking over 90 seconds — fixing those (they were doing full DB resets unnecessarily) was faster than any infra change.",
            },
            {
                "author": "eve@example.com",
                "body": "Great breakdown. What CI provider are you on? We're on GitHub Actions and have been hitting concurrency limits that cap how much parallelization we can actually achieve. Curious whether you hit any ceiling on the number of parallel jobs.",
            },
            {
                "author": "frank@example.com",
                "body": "The nine engineering hours per day calculation is exactly the kind of framing you need to get leadership buy-in for this work. 'Make CI faster' doesn't get prioritized; 'we're burning a full headcount equivalent on wait time' gets a meeting on the calendar.",
            },
        ],
    },
    {
        "title": "The hidden cost of ORMs at scale",
        "author": "dave@example.com",
        "body": """SQLAlchemy got us to product-market fit. It let us move fast, iterate on the schema without writing migrations by hand, and keep junior engineers productive without requiring deep SQL knowledge. We have nothing against ORMs as a concept. But when our database started hitting 15,000 queries per second and our p99 latency climbed past 800ms, we had to face what we'd been papering over for two years.

The N+1 query problem is well-documented but surprisingly hard to catch in development. You write post.comments and it looks like one operation. In SQLAlchemy with lazy loading, it becomes one query to fetch the post and one query per post to fetch its comments — so listing 50 posts fires 51 queries. We only caught this because we added SQLAlchemy's echo mode to our staging environment and someone finally looked at the output during a load test. The fix (eager loading with joinedload or selectinload) is straightforward once you know to look, but we had dozens of these lurking in the codebase.

Connection pool exhaustion was subtler. Our app servers were configured with SQLAlchemy's default pool size of 5 connections per process. With 20 app servers and several Celery workers, we could spike to over 200 concurrent connections on the database. PostgreSQL starts degrading well before its connection limit — we were seeing lock contention and query queue buildup that looked like slow queries but was actually connection starvation. PgBouncer in transaction mode, tuned pool sizing, and setting statement_timeout on the connection fixed it.

The lesson isn't 'don't use ORMs.' It's 'instrument your ORM from day one.' Query count per request, slow query logging, connection pool metrics — these should be in your observability stack before you hit scale, not after. We now have a CI check that fails if any endpoint generates more than 10 queries per request. It sounds arbitrary but it's caught three N+1 regressions in the past six months.""",
        "comments": [
            {
                "author": "alice@example.com",
                "body": "The CI check for query count per endpoint is a brilliant idea and I'm stealing it immediately. We use Django's assertNumQueries in tests for critical paths but having it as a hard limit on every endpoint would have caught the N+1 we had in production last month.",
            },
            {
                "author": "bob@example.com",
                "body": "We went through the same PgBouncer journey. One thing worth noting: transaction mode PgBouncer breaks advisory locks and some other PostgreSQL session-level features. If you're using pg_try_advisory_lock anywhere for distributed locking, you'll need to handle that separately.",
            },
            {
                "author": "carol@example.com",
                "body": "Great post. Have you looked at SQLAlchemy's 2.0 style with explicit eager loading declarations? The new relationship() lazy='raise' option is a game changer — it makes lazy loading fail loudly in development so you catch N+1s before they ever reach staging.",
            },
            {
                "author": "frank@example.com",
                "body": "The 'one query per post to fetch comments' example is exactly the kind of thing that code review misses because it looks fine in isolation. We added a middleware that logs a warning whenever a single request executes more than 20 queries. Noisy at first, but invaluable.",
            },
        ],
    },
    {
        "title": "On-call rotation redesign: what we got wrong the first time",
        "author": "eve@example.com",
        "body": """Our first on-call rotation was a disaster in slow motion. We didn't realize it for almost eight months because the suffering was distributed — each engineer was only on-call one week in six, so nobody had enough context to see the systemic problem. It took an anonymous retrospective where someone wrote 'I have had three anxiety attacks on my on-call weeks and I am considering leaving the company' to make us actually look at the data.

The data was grim. Average of 11 pages per on-call week. Mean time to resolve was 47 minutes. Forty-three percent of pages happened between midnight and 6am. Forty percent of those midnight pages were for the same three alerts that were either misconfigured thresholds or known flapping issues that nobody had prioritized fixing because they weren't 'urgent' during business hours. We had built a system that punished the on-call engineer for the team's collective failure to pay down alert debt.

The first redesign mistake: we increased the rotation size without fixing the alert quality. Going from 6 people to 10 meant each person was on-call less often, but the experience was still terrible — just less frequent. We had optimized for duration of exposure rather than quality of exposure. An engineer who gets paged twice in a week for well-documented, clearly actionable alerts has a fine week. An engineer who gets paged eleven times for vague, undocumented alerts that require waking up a senior engineer anyway has a terrible week regardless of how often it happens.

What actually worked: a three-month sprint to get alert actionability above 90% (every alert has a runbook, a clear owner, and has fired at least once in the past 30 days in a real incident). A 'no new alerts without runbooks' policy enforced in CI. A weekly 30-minute alert review meeting where the previous week's on-call engineer walks through every page. And a secondary on-call role (not paged directly, but available as escalation) so the primary never feels alone. The number of pages dropped from 11 to 3 per week within two months. Voluntary on-call participation — meaning people who are off-rotation helping during major incidents — went up noticeably once engineers stopped dreading it.""",
        "comments": [
            {
                "author": "alice@example.com",
                "body": "The anonymous retrospective finding is sobering. We had a similar moment when we looked at our PTO patterns and realized engineers consistently took PTO the week after their on-call rotation. That's a pretty clear signal that the rotation is not sustainable.",
            },
            {
                "author": "bob@example.com",
                "body": "The 'no new alerts without runbooks' CI check is something we implemented last year and it's genuinely changed our culture around alerting. The friction of writing a runbook also forces you to think about whether the alert is actually actionable, which catches a lot of noise before it gets deployed.",
            },
            {
                "author": "carol@example.com",
                "body": "We went through the same thing. One addition that helped us enormously: tracking 'time to first meaningful action' separately from 'time to resolve.' A lot of our MTTR looked bad because engineers were spending 15 minutes just figuring out what service was affected. Better dashboards cut that time dramatically without changing the underlying resolution speed.",
            },
            {
                "author": "dave@example.com",
                "body": "Have you tried doing on-call 'dry runs' where a senior engineer shadows a junior engineer's first on-call week? Not to take over, just to be present. We found it dramatically reduced anxiety for new on-call engineers and surfaced a ton of runbook gaps that only became visible when someone was following them for the first time under pressure.",
            },
            {
                "author": "frank@example.com",
                "body": "Great post, and thanks for being honest about what you got wrong the first time. Most postmortems on on-call redesigns only share the final solution, not the failed intermediate attempts. The 'increase rotation size' false start is something we also did and I've never seen it written about openly before.",
            },
        ],
    },
]


def seed():
    db = SessionLocal()
    try:
        existing = db.query(models.Post).count()
        if existing > 0:
            print(f"Database already has {existing} posts. Skipping seed.")
            return

        for post_data in POSTS:
            comments_data = post_data.pop("comments")
            post = models.Post(**post_data)
            db.add(post)
            db.flush()

            for comment_data in comments_data:
                comment = models.Comment(post_id=post.id, **comment_data)
                db.add(comment)

        db.commit()
        print(f"Seeded {len(POSTS)} posts with comments.")
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    seed()
