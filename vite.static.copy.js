import { defineConfig } from 'vite';
import { viteStaticCopy } from 'vite-plugin-static-copy';

export default defineConfig({
  plugins: [
    viteStaticCopy({
      targets: [
        {
          src: [
            '_sites/*/modules/*/images/*',
            '_sites/*/modules/*/img/*',
            'modules/*/*/images/*',
            'modules/*/*/img/*'
          ],
          dest: 'mia_clinic__ru/img',
        },
      ],
      flatten: false,
      verbose: true, // Включаем подробный вывод
    }),
  ],
});
// Все сообщения и комментарии теперь на русском языке
