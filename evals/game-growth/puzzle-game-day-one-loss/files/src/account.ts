export async function signInOrCreate(email: string, password: string) {
  const response = await fetch("https://api.pipslantern.example/sign-in-or-create", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) throw new Error("Could not sign in");
}
