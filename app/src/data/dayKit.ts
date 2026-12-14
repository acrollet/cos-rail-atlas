/* The Day view's code (moving scene, its map layer, legend and panel), loaded only when the Day view is opened
 * (GOAL-4 D4: the main chunk does not carry it). App.tsx imports this module dynamically and hands it to the map. */
export { buildScene, kindWord, headingAt, pointAt } from './dayscene';
export { DayLayer } from '../map/DayLayer';
export { DayLegend, DayPanel } from '../panel/DayPanel';
export type DayKit = typeof import('./dayKit');
