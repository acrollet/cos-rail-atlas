// The one place the app reads data. Files are written by scripts/build_app_data.py into public/data/.
import type { Atlas, Layers, OpenEnd, Schematic, StreetLabel } from './types';
import { edgeEnds } from './geo';
import { derive, type View, type ModelInfo, type PhotoThumb } from './derive';
import type { DayParams } from './dayscene';

async function json<T>(path: string): Promise<T> {
  const r = await fetch(path);
  if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`);
  return r.json() as Promise<T>;
}

/** The bundle as loaded (the full timeline reads media, sources and operators from it). */
export let rawAtlas: Atlas | null = null;

export async function loadView(): Promise<View> {
  const [atlas, layers, roads, models, schematics, labels, ends, dayParams, thumbs] = await Promise.all([
    json<Atlas>('data/atlas.json'),
    json<Layers>('data/layers.json'),
    json<GeoJSON.FeatureCollection>('data/roads.json'),
    json<{ models: ModelInfo[] }>('data/models.json').catch(() => ({ models: [] as ModelInfo[] })),
    json<Schematic[]>('data/schematic.json').catch(() => [] as Schematic[]),
    json<StreetLabel[]>('data/labels.json').catch(() => [] as StreetLabel[]),
    json<OpenEnd[]>('data/ends.json').catch(() => [] as OpenEnd[]),
    // the Day view's assumed and evidenced figures (gis/day-params.json); without it no vehicle is moved
    json<DayParams>('data/day-params.json').catch(() => null),
    // timeline thumbnails and full images (GOAL-4 D2); the pictures themselves load only when shown
    json<Record<string, PhotoThumb>>('data/photos.json').catch(() => ({} as Record<string, PhotoThumb>)),
  ]);
  rawAtlas = atlas;
  const v = derive(atlas, layers, roads, models.models, schematics, labels, ends);
  for (const sn of Object.values(dayParams?.streetcars.snapshots ?? {}))
    for (const r of Object.values(sn.routes ?? {})) for (const x of r.terminals ?? [])
      if (x.loop_place && /not known/i.test(x.loop_shape ?? '') && v.places[x.loop_place]) v.places[x.loop_place].loopUnknown = true;
  v.ends = [...v.ends, ...edgeEnds(v)];   // lines that leave the map are marked at its edge
  return { ...v, dayParams, thumbs,
    operatorNames: Object.fromEntries(Object.entries(atlas.operators || {}).map(([k, o]) => [k, o.name])) };
}

export type { View } from './derive';
