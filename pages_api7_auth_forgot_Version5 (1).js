import { connectToDatabase } from "../../../lib/mongo";
import { sendMail, sendSMS } from "../../../lib/notify";
import { v4 as uuidv4 } from "uuid";

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).end();

  const { value, type } = req.body;
  const db = await connectToDatabase();

  const user =
    type === "email"
      ? await db.collection("usuarios").findOne({ email: value })
      : await db.collection("usuarios").findOne({ telefone: value });

  if (!user) return res.status(404).json({ message: "Usuário não encontrado." });

  const token = uuidv4();
  await db.collection("usuarios").updateOne(
    { id: user.id },
    { $set: { reset_token: token, reset_expires: Date.now() + 1000 * 60 * 30 } }
  );

  if (type === "email") {
    await sendMail(value, "Recuperação de senha", `Use este código/token para redefinir sua senha: ${token}`);
  } else {
    await sendSMS(value, `Código para redefinir senha: ${token}`);
  }

  res.json({ message: `Token enviado para seu ${type === "email" ? "e-mail" : "telefone"}.` });
}