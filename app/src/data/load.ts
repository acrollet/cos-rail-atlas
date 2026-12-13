// The one place the app reads data. Files are written by scripts/build_app_data.py into public/data/.
import type { Atlas, Layers, Schematic } from './types';
import { derive, type View, type ModelInfo } from './derive';

async function json<T>(path: string): Promise<T> {
  const r = await fetch(path);
  if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`);
  return r.json() as Promise<T>;
}

export async function loadView(): Promise<View> {
  const [atlas, layers, roads, models, schematics] = await Promise.all([
    json<Atlas>('data/atlas.json'),
    json<Layers>('data/layers.json'),
    json<GeoJSON.FeatureCollection>('data/roads.json'),
    json<{ models: ModelInfo[] }>('data/models.json').catch(() => ({ models: [] as ModelInfo[] })),
    json<Schematic[]>('data/schematic.json').catch(() => [] as Schematic[]),
  ]);
  return derive(atlas, layers, roads, models.models, schematics);
}

export type { View } from './derive';
