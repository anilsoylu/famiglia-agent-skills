import { useEffect, useState } from "react";
import { Button, Text, TextInput, View } from "react-native";
import { signInOrCreate } from "../account";
import { track } from "../analytics";

export function AccountScreen({ onDone }: { onDone: () => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  useEffect(() => track("account_shown"), []);

  const ready = email.includes("@") && password.length >= 8;

  return (
    <View>
      <Text>Create an account to start your adventure</Text>
      <TextInput placeholder="Email" value={email} onChangeText={setEmail} />
      <TextInput placeholder="Password" secureTextEntry value={password} onChangeText={setPassword} />
      <Button
        title="Continue"
        disabled={!ready}
        onPress={async () => {
          await signInOrCreate(email, password);
          onDone();
        }}
      />
    </View>
  );
}
