import { NextResponse } from "next/server";
import { loadSnapshot } from "@/lib/data";

export async function GET() {
  const data = loadSnapshot();
  return NextResponse.json(data);
}
