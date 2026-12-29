import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import Papa from 'papaparse';
import { aggregate, attribute, drivers, groupBy, value, delta, BASE_FIELDS } from '../src/lib/metrics.js';
import { parseDate, toKey, segmentKey, normalise } from '../src/lib/data.js';

const near = (a, b, msg) => assert.ok(Math.abs(a - b) < 1e-6 * Math.max(1, Math.abs(b)), `${msg || ''} ${a} vs ${b}`);
const read = (f) => Papa.parse(fs.readFileSync(new URL(`../public/data/${f}`, import.meta.url), 'utf8'), { header: true, skipEmptyLines: true });
const csv = read('co_data.csv');
const loaded = normalise(csv.data, csv.meta.fields, 'CO');
const rows = loaded.rows || loaded;
const month = (m) => rows.filter((r) => r.monthKey === m);

test('every demo row loads with a date', () => assert.equal(rows.length, csv.data.length));

test('rates come from totals, not from averaging rows', () => {
  const a = aggregate(month('2026-11'));
  near(value(a, 'cpo'), a.cost / a.orders);
  near(value(a, 'ctr'), (a.clicks / a.delivered) * 100);
  near(value(a, 'cvr'), (a.orders / a.clicks) * 100);
});

for (const key of ['cpo', 'ctr', 'cpc', 'cir', 'orders', 'cost']) {
  for (const dim of ['channel', 'product', 'audience']) {
    test(`${key} by ${dim}: contributions add up to the whole change`, () => {
      const a = attribute(key, groupBy(month('2026-12'), (r) => r[dim]), groupBy(month('2026-11'), (r) => r[dim]));
      assert.ok(a.rows.length > 1);
      near(a.rows.reduce((s, r) => s + r.contrib, 0), a.totalDelta);
      if (a.isRatio) a.rows.forEach((r) => near(r.rate + r.mix, r.contrib));
    });
  }
}

test('funnel drivers add up to the whole change', () => {
  for (const key of ['cpo', 'orders', 'cpc', 'cir']) {
    const d = drivers(key, aggregate(month('2026-12')), aggregate(month('2026-11')));
    near(d.factors.reduce((s, f) => s + f.contrib, 0), d.total, key);
  }
});

test('the planted December problem can be found', () => {
  const by = (m) => groupBy(month(m), (r) => r.channel);
  const now = by('2026-12'), before = by('2026-11');
  const wa = [...now.keys()].find((k) => /whatsapp/i.test(k));
  const drop = 1 - value(now.get(wa), 'ctr') / value(before.get(wa), 'ctr');
  assert.ok(drop > 0.15 && drop < 0.4, `WhatsApp CTR fell ${(drop * 100).toFixed(1)}%`);
  const f = drivers('cpc', now.get(wa), before.get(wa)).factors.sort((x, y) => Math.abs(y.contrib) - Math.abs(x.contrib));
  assert.equal(f[0].factor, 'ctr');
});

test('the segment columns agree with the campaign name', () => {
  for (const r of csv.data) {
    const [, prefix, people, segments, channel] = r.campaign_name.split('_');
    assert.equal(prefix, r.Campaign_Type + r.Audience_Type + r.Product_Segment);
    assert.equal(people, r.Age_Group + r.Gender + r.Location);
    assert.equal(segments, [r.Segment_1, r.Segment_2, r.Segment_3, r.Segment_4].join('-'));
    assert.equal(channel, r.Channel);
  }
});

test('dates are read day first', () => {
  for (const s of ['2026-11-03', '03/11/26', '03/11/2026', '03-11-2026', '03-Nov-26']) assert.equal(toKey(parseDate(s)), '2026-11-03', s);
  assert.equal(parseDate('not a date'), null);
});

test('small cases', () => {
  assert.equal(segmentKey(['C3D', 'Y00', 'X00', 'W00']), 'C3D');
  assert.equal(segmentKey(['GEN', 'EXP', 'X00', 'W00']), 'GEN-EXP');
  assert.deepEqual(delta(5, 0), { abs: 5, pct: null, isNew: true });
  const empty = aggregate([]);
  assert.equal(value(empty, 'cpo'), null, 'no orders: no CPO, not Infinity');
  BASE_FIELDS.forEach((f) => assert.equal(empty[f], 0));
});
