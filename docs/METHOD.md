# How a change is explained

## The question

Cost per order (CPO) went up. Was it one channel getting worse, or more of the budget going to an expensive channel? The two need different fixes.

## Splitting the change

CPO is cost ÷ orders. For each group, such as WhatsApp:

- **Contribution** = the group's cost ÷ total orders now, minus the same before. Contributions add up exactly to the total change.
- **Rate effect** = the part caused by the group's own CPO changing.
- **Mix effect** = the part caused by the group's share of orders changing.

## Splitting the funnel

`CPO = cost per sent ÷ (delivery rate × CTR × conversion rate)`

The change is shared between these steps with the log-mean (LMDI) method. Unlike changing one step at a time, the answer doesn't depend on the order of the steps, and nothing is left unexplained.

## Worked example

The demo data has a planted problem in December: WhatsApp CTR drops by about 28%, and SMS volume rises by about 60%.

1. **Overview:** compare December with November and look at CPO.
2. **Delta Explorer:** click CPO and split by channel.
3. Click WhatsApp and read the funnel. CTR should explain most of its change.
4. **Storyboard:** see whether the automatic text reaches the same answer.

November also includes part of the festive season, when conversion was higher, so not all of the change comes from the planted problem. Comparing with the 3-month average helps separate the two.

## Limits

This shows where a number moved, not why customers behaved differently. It finds what to test next. It doesn't replace the test.
