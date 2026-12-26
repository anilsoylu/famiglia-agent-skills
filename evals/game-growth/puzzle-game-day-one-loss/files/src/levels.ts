export type Level = { id: number; mirrors: number; bestSolution: number; moves: number };

export const LEVELS: Level[] = [
  { id: 1, mirrors: 2, bestSolution: 3, moves: 10 },
  { id: 2, mirrors: 3, bestSolution: 5, moves: 12 },
  { id: 3, mirrors: 6, bestSolution: 14, moves: 14 },
  { id: 4, mirrors: 4, bestSolution: 7, moves: 13 },
  { id: 5, mirrors: 4, bestSolution: 8, moves: 14 },
  { id: 6, mirrors: 5, bestSolution: 9, moves: 15 },
  // levels 7-60 are loaded from assets/levels.json
];
