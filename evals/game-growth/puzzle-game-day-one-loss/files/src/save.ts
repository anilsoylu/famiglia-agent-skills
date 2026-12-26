import AsyncStorage from "@react-native-async-storage/async-storage";

const KEY = "progress";
const SAVE_EVERY = 5;

export type Progress = { level: number; coins: number };

export async function saveProgress(progress: Progress) {
  if ((progress.level - 1) % SAVE_EVERY !== 0) return;
  await AsyncStorage.setItem(KEY, JSON.stringify(progress));
}

export async function loadProgress(): Promise<Progress | null> {
  const raw = await AsyncStorage.getItem(KEY);
  return raw ? JSON.parse(raw) : null;
}
