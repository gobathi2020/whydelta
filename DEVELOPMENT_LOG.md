# Development log

The first version was built on 24 and 25 November 2026. The code history in this repository starts with the December rebuild.

| Step | Question it answers |
| --- | --- |
| Overview, Comparisons, Month on Month | What changed? |
| Delta Explorer | Which channel, audience or product caused it, and was it a worse rate or a different mix? |
| Journeys | Is one step of a journey pulling it down? |
| Storyboard | Can the first draft of the explanation write itself? |
| Review Report | Can it leave the dashboard as an editable PowerPoint? |
| Average of 3 / 6 / 12 months | Was last month a fair comparison at all? |

## December 2026: rebuild for this demo

- New synthetic data for a Flipkart-style shop: 36,364 rows across a full year, up from about 16,300
- Fixed the generator: the segment, age, gender and location columns now match the campaign name
- Added growth, weekend and festive patterns, plus one planted problem in December to find
- Split the chart library into its own file, which clears the build's size warning
- Added tests for the metric and attribution maths, and a method document
- Named the project WhyDelta, after the question it answers
