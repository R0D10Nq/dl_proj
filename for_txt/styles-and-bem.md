---
sidebar_label: "БЭМ и верстка"
slug: bem
sidebar_position: 2
---

# Внутренний стандарт верстки по БЭМ

## Общие правила верстки
1. Верстка должна быть адаптивной (резиновой) не должна разрушаться при изменении размеров экрана, не должна разваливаться при изменении контента
2. Код должен кратким и универсальным, легко масштабироваться, соответствовать код стайлу
3. Использовать [БЭМ](https://ru.bem.info/methodology/quick-start/)
4. Первый экран должна быть самым быстрым (используем lazy-load, если он очевидно замедляет визуальное отображение первого экрана из-за ожидания JavaScript)
5. Уточнять у дизайнера (как поступить), если текст, картинка или др. элемент становится нечитаемый или невидимый. (можно добавить тень, обводку и др подходы, такие мелочи влияют на UX и как следствие на конверсию)

## Правила использования БЭМ в стилях
### Подключение файлов
Для указания путей к файлам используются webpack алиасы, а не относительные пути
```scss title="style.scss"
.block {
    background-image: url(~app_images/icons/sign-up-now/clock.svg);
}
```

### Псевдоэлементы (`&::after`, `&::before`, etc...)
Псевдоэлементы пишутся с двумя двоеточиями. Для указания `content:` используются одинарные кавычки
```scss title="style.scss"
.block {

    &::after,
    &::before {
        content: '';
    }
}
```

### Сахар с амперсандами (`&__`)
Сахар с амперсандом не используется, так неудобно искать блоки стилей, код менее читабельный<br/>
Иногда вложенность настолько большая, что начинаешь путать, что же там в амперсанде лежит
```scss title="style.scss"
.block {
    background-image: url(~app_images/icons/sign-up-now/clock.svg);

    &::before,
    &::after {
        content: '';
    }

    // error-start
    &__element {
        // Так не надо делать
    }
    // error-end
}
```

### Элементы и модификаторы "снаружи"
Пишем элементы снаружи, так же пишутся модификаторы
```scss title="style.scss"
.block {

}

.block__element {

}

.block__element_modificator {

}
```

### Медиа-запросы пишутся в самом конце файла в порядке убывания (`@media`)
Медиазапросы пишем в самом низу файла. Это удобно тем, что блок для определённого брейкпоинта один и при вёрстке адаптива не приходится прыгать в блок каждого элемента, что прописать медиазапрос там.<br/>
Верстаем «Desktop First», так всем привычно, а так же дизайнеры рисуют вначале PC версию и зачастую вёрстка начинается до завершения отрисовки адаптивов
```scss title="style.scss"
@media screen and (max-width: 1280px) {

    .block {

    }
}

@media screen and (max-width: 1024px) {

    .block {

    }
}
```

## Правила построения имен классов и написания свойств
### Допускаются классы из нескольких слов разделенных между собой дефисом `-`
```scss title="style.scss"
.imaged-block {

}
```
### Использование классов состояний описывается только через наследование
```scss title="style.scss"
.block {

    &.active {

    }
}
```
### wrapper - это обертка блока который идет после (должна быть выше) - так правильно
```scss title="style.scss"
// correct-next-line
.block-wrapper {

  .block {

    // error-start
    .block-wrapper {
      // Так не надо делать
    }
    // error-end
  }
}
```
### Для `background` свойства пишутся отдельно
Для "background" - свойства пишутся отдельно (касается не только block-image но и других свойтв, например block-color)<br/>
Если нет отстрой необходимости на фон не надо ставить множество картинок (в поддержке и позиционировании
затрачивает много времени.)
```scss title="style.scss"
.block-image {
    background-image: initial;
    background-size: 100% auto;
    background-position: center;
    background-repeat: no-repeat;
}
```

### Для `margin`, `padding` - свойства пишутся отдельно, если только вы не изменяете все величины
```scss title="style.scss"
.block-margin {
    // Аналогично для "padding"
    margin-left: 30px;
    margin-right: 30px;
    margin-top: 45px;

    // correct-next-line
    margin: 30px 45px; // - Правильно

    // error-start
    margin: 45px 30px 0; // - Так не правильно, если не было необходимости обнулять "margin-bottom"
    margin: 0 35px; // - Так не правильно, если не было необходимости обнулять "margin-bottom"
    // error-end
}
```

### Если `flex` состоит из равных блоков то размер вложенных элементов считается в % и учитываются внешние отступы
```scss title="style.scss"
.block-flex { // Получится 2 равных блока в 50% и margin по центру в 30px
    display: flex;
    margin-left: -15px;
    margin-right: -15px;

    > * {
        flex: 1 0 calc(50% - 30px);
        margin-left: 15px;
        margin-right: 15px;
    }
}
```

### Для `grid-area` используются имена классов
```scss title="style.scss"
.block-grid__item {
    grid-area: block-grid__item; // Допускается сокращение по первым буквам блока "bg__item"
}
```

## Распространенные ошибки при написании CSS при использовании BEM

### Вложенные блоки и элементы из других блоков
**Неправильно!**<br/>
Не разрешается создавать блоки внутри блоков<br/>
Если вы запускаете новый блок, вам не разрешается выполнять элементы из другого блока
```html title="layout.html"
// error-start
<!-- Wrong -->
<section class="card">
    <div class="header">
        <h2 class="card__headline"></h2>
    </div>
</section>
// error-end

// correct-start
<!-- Correct -->
<section class="card">
    <div class="card__header">
        <h2 class="card__headline"></h2>
    </div>
</section>
// correct-end
```
### Правнуки
В BEM нет ни внуков, ни правнуков. Вместо этого можно использовать «нормальные» элементы блока.<br/>
(Иногда допускается создание внуков и правнуков, если блок с большой вложенностью и не используются сквозные стили)
```html title="layout.html"
// error-start
<!-- Wrong -->
<section class="card">
    <div class="card__header">
        <h2 class="card__header__headline"></h2>
    </div>
</section>
// error-end

// correct-start
<!-- Correct -->
<section class="card">
    <div class="card__header">
        <h2 class="card__headline"></h2>
    </div>
</section>
// correct-end

// exception-start
<!-- Exception -->
<section class="main-page-header">
    <div class="main-page-header__img"></div>
    <div class="main-page-header__info">
        <div class="main-page-header__reviews">
            <div class="main-page-header__reviews__title"></div>
            <div class="main-page-header__reviews__grid"></div>
            <div class="main-page-header__quote"></div>

             <!-- (или) Если блок последний и дальше нет вложенности,
                    то можно пойти путем наследования классов -->

            <div class="title"></div>
            <div class="grid"></div>
            <div class="quote"></div>

        </div>
    </div>
</section>
// exception-end
```

### Модификаторы без базового класса
Модификаторы не могут существовать без базового блока или элемента.
```html title="layout.html"
// error-start
<!-- Wrong -->
<section class="card_highlight">
    <div class="card__header"></div>
</section>
// error-end

// correct-start
<!-- Correct -->
<section class="card card_highlight">
    <div class="card__header"></div>
</section>
// correct-end

// error-start
<!-- Wrong -->
<section class="card">
    <div class="card__header_important"></div>
</section>
// error-end

// correct-start
<!-- Correct -->
<section class="card">
    <div class="card__header card__header_important"></div>
</section>
// correct-end
```
### Слишком большие блоки
Не стоит создавать действительно большие блоки. Идея BEM заключается в создании модульных и многоразовых блоков.
```html title="layout.html"
// error-start
<!-- Wrong -->
<body class="body">
    <header class="body__header"></header>
    <main class="body__main"></main>
    <footer class="body__footer"></footer>
</body>
// error-end

// correct-start
<!-- Correct -->
<body class="body">
    <header class="header"></header>
    <main class="main"></main>
    <footer class="footer"></footer>
</body>
// correct-end
```
