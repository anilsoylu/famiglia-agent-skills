import { useEffect, useState } from "react";
import { Button, Text, View } from "react-native";
import { maybeShowAd } from "../ads";
import { track } from "../analytics";
import { Board } from "../native/board";
import { LEVELS } from "../levels";
import { saveProgress } from "../save";
import { COINS_PER_WIN } from "../shop";

type Props = { level: number; onNextLevel: () => void };

export function GameScreen({ level, onNextLevel }: Props) {
  const [coins, setCoins] = useState(0);
  const [result, setResult] = useState<"playing" | "won" | "lost">("playing");
  const current = LEVELS[level - 1];

  useEffect(() => {
    setResult("playing");
    maybeShowAd(level).then(() => track(`level_${level}_start`));
  }, [level]);

  async function onWin() {
    track(`level_${level}_win`);
    setCoins(coins + COINS_PER_WIN);
    await saveProgress({ level: level + 1, coins: coins + COINS_PER_WIN });
    setResult("won");
  }

  if (result === "won") return <Button title="Next level" onPress={onNextLevel} />;
  if (result === "lost")
    return (
      <View>
        <Text>Out of moves!</Text>
        <Button title="Try again" onPress={() => setResult("playing")} />
      </View>
    );
  return <Board level={current} moves={current.moves} onWin={onWin} onLose={() => setResult("lost")} />;
}
