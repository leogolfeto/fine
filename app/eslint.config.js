// Limites da constitution do Fine (ver docs/padroes-de-codigo.md).
// O aviso acima de 300 linhas por arquivo vem de scripts/check_limits.py;
// aqui fica o bloqueio duro.
const { defineConfig } = require('eslint/config');
const expoConfig = require('eslint-config-expo/flat');

module.exports = defineConfig([
  expoConfig,
  {
    ignores: ['dist/*', '.expo/*', 'node_modules/*'],
  },
  {
    rules: {
      complexity: ['error', 4],
      'max-lines': ['error', { max: 350, skipBlankLines: false, skipComments: false }],
      'max-lines-per-function': ['error', { max: 30, skipBlankLines: false, skipComments: false }],
    },
  },
]);
