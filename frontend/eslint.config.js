import tseslint from "typescript-eslint";
export default [
  { ignores: ["dist/**", "src/lib/health.generated.ts"] },
  ...tseslint.configs.recommended,
];
