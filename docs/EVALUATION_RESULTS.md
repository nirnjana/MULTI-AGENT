# Evaluation Results

Generated against `http://host.docker.internal:8000` using `semantic` retrieval.

| Metric | Result |
|---|---:|
| Routing accuracy | 100.0% (10/10) |
| Retrieval recall@3 | 100.0% (9/9) |
| Mean response time | 138.2 ms |
| Median response time | 104.4 ms |
| P95 response time | 301.3 ms |

| Query | Selected agents | Route correct | Retrieved sources | Source found | Latency (ms) |
|---|---|---:|---|---:|---:|
| I was charged twice for one order | billing | yes | billing-faq.md, refund-policy.md, product-guide.md | yes | 112.0 |
| When will my approved refund reach my bank? | billing | yes | refund-policy.md, billing-faq.md, shipping-policy.md | yes | 85.9 |
| Premium is locked even though payment succeeded | billing, technical, product | yes | billing-faq.md, product-guide.md, technical-support.md | yes | 77.0 |
| The app crashes whenever I open it | technical | yes | technical-support.md, billing-faq.md, refund-policy.md | yes | 80.4 |
| I cannot login and the reset link expired | technical | yes | technical-support.md, billing-faq.md, refund-policy.md | yes | 87.6 |
| What benefits are included with Premium? | product | yes | product-guide.md, billing-faq.md, refund-policy.md | yes | 121.7 |
| Can every product get same-day delivery? | product | yes | product-guide.md, shipping-policy.md, refund-policy.md | yes | 156.5 |
| How long does standard shipping take? | faq | yes | shipping-policy.md, refund-policy.md, billing-faq.md | yes | 96.8 |
| I am unhappy and want a human manager | complaint | yes | technical-support.md, refund-policy.md, billing-faq.md | n/a | 301.3 |
| Can I change my delivery address after dispatch? | faq | yes | shipping-policy.md, refund-policy.md, billing-faq.md | yes | 263.0 |
