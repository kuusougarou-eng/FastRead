import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        rs: {
          ink: "#080A0C",
          shell: "#0E1113",
          surface: "#14181B",
          raised: "#1C2226",
          line: "#2D3439",
          text: "#F3EBDD",
          muted: "#A69C8C",
          dim: "#6F756F",
          page: "#F6EEDB",
          pageLine: "#D8C9A8",
          amber: "#F2B84B",
          amberSoft: "#5A421D",
          teal: "#63B7A7",
          tealSoft: "#193E39",
          danger: "#E56353",
          dangerSoft: "#4B2420"
        }
      }
    }
  },
  plugins: []
};

export default config;
