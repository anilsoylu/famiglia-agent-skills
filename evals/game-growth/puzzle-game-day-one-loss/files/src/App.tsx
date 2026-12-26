import { useEffect, useState } from "react";
import { track } from "./analytics";
import { loadRemoteConfig } from "./config";
import { askForNotifications, scheduleReminders } from "./notifications";
import { loadProgress } from "./save";
import { AccountScreen } from "./screens/AccountScreen";
import { GameScreen } from "./screens/GameScreen";
import { LoadingScreen } from "./screens/LoadingScreen";
import { StarterOffer } from "./screens/StarterOffer";
import { StoryIntro } from "./screens/StoryIntro";
import { Tutorial } from "./screens/Tutorial";
import { askForTracking } from "./tracking";

type Step = "loading" | "account" | "story" | "tutorial" | "offer" | "game";

export default function App() {
  const [step, setStep] = useState<Step>("loading");
  const [level, setLevel] = useState(1);

  useEffect(() => {
    (async () => {
      track("app_open");
      await loadRemoteConfig();
      const progress = await loadProgress();
      if (progress) {
        setLevel(progress.level);
        setStep("offer");
        return;
      }
      setStep("account");
    })();
  }, []);

  async function onAccountDone() {
    track("account_done");
    await askForNotifications();
    await askForTracking();
    await scheduleReminders();
    setStep("story");
  }

  if (step === "loading") return <LoadingScreen />;
  if (step === "account") return <AccountScreen onDone={onAccountDone} />;
  if (step === "story") return <StoryIntro onDone={() => setStep("tutorial")} />;
  if (step === "tutorial") return <Tutorial onDone={() => setStep("offer")} />;
  if (step === "offer") return <StarterOffer onClose={() => setStep("game")} />;
  return <GameScreen level={level} onNextLevel={() => setLevel(level + 1)} />;
}
