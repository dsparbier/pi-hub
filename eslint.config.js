// ESLint flat config for pi-hub (plan [154], step 2).
// Rules that are switched off here carry a reason. No eslint-disable comments in source.
import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'
import react from 'eslint-plugin-react'

export default [
  // src/fleet-ui is vendored from ~/projects/_fleet/fleet_ui (sync.sh). Fixes are made upstream, not here.
  { ignores: ['dist/**', 'node_modules/**', 'coverage/**', 'src/fleet-ui/**'] },
  js.configs.recommended,
  {
    files: ['src/**/*.{js,jsx}'],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: 'module',
      globals: globals.browser,
      parserOptions: { ecmaFeatures: { jsx: true } },
    },
    plugins: { 'react-hooks': reactHooks, react },
    settings: { react: { version: '18.3' } },
    rules: {
      // JSX usage marks components and React as used (no-unused-vars would flag them otherwise).
      'react/jsx-uses-vars': 'error',
      'react/jsx-uses-react': 'error',
      // Rules of hooks: the real defect class. Kept as errors.
      'react-hooks/rules-of-hooks': 'error',
      'react-hooks/exhaustive-deps': 'warn',
      // Off, with reason: the React Compiler rules in eslint-plugin-react-hooks v7 (refs,
      // set-state-in-effect, purity). The app predates them, and enforcing them would be a
      // refactor of working components. Revisit when the team decides to adopt the compiler.
      'react-hooks/refs': 'off',
      'react-hooks/set-state-in-effect': 'off',
    },
  },
  {
    files: ['tests/**/*.mjs', 'scripts/**/*.mjs', 'eslint.config.js', 'vite.config.js'],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: 'module',
      globals: globals.node,
    },
  },
]
