# CS2 Server Build

Повна збірка CS2 сервера з плагінами та конфігураціями.

## Структура збірки:

```
cs2-server-build/
├── addons/                              # Плагіни та фреймворки
│   ├── metamod/                         # Metamod:Source фреймворк
│   └── counterstrikesharp/              # CounterStrikeSharp API
│       ├── plugins/                     # Плагіни
│       │   ├── IksAdmin/               # Система адміністрування  
│       │   ├── RanksCore/              # Статистика гравців
│       │   ├── VIPCore/                # VIP система
│       │   ├── WeaponPaints/           # Скіни зброї та агентів
│       │   ├── AFKManager/             # AFK менеджер
│       │   ├── Advertisement/          # Реклама в чаті
│       │   └── MenuManager/            # Менеджер меню
│       └── configs/                    # Конфігурації плагінів
└── cfg/                                # Конфігураційні файли сервера
    ├── server.cfg                      # Головна конфігурація
    ├── gamemode_casual.cfg             # Налаштування Casual режиму
    ├── gamemode_competitive.cfg        # Налаштування Competitive режиму
    ├── gamemode_gungame.cfg            # Налаштування Gun Game режиму
    └── gamemode_deathmatch.cfg         # Налаштування Deathmatch режиму
```

## Встановлення:

1. Скопіюйте всі файли збірки до кореневої папки вашого CS2 сервера
2. Налаштуйте конфігураційні файли у папці `cfg/`
3. Налаштуйте плагіни у папці `addons/counterstrikesharp/configs/`
4. Запустіть сервер

## Плагіни що включені:

### Основні компоненти:
- **Metamod:Source** - базовий фреймворк для плагінів
- **CounterStrikeSharp** - сучасний API для CS2

### Адміністрування та модерація:
- **IksAdmin** - повнофункціональна система адміністрування
- **AFKManager** - автоматичне управління AFK гравцями

### Статистика та рейтинг:
- **RanksCore** - система рангів та статистики гравців

### VIP система:
- **VIPCore** - гнучка VIP система з модулями

### Кастомізація:
- **WeaponPaints** - система скінів зброї та агентів
- **Advertisement** - реклама та повідомлення в чаті
- **MenuManager** - керування ігровими меню

## Налаштування бази даних:

Більшість плагінів потребують MySQL бази даних. Налаштуйте підключення у відповідних конфігураційних файлах:

- `addons/counterstrikesharp/plugins/IksAdmin/configs/core.json`
- `addons/counterstrikesharp/configs/plugins/RanksCore/ranks.json`
- `addons/counterstrikesharp/configs/plugins/VIPCore/vip_core.json`
- `addons/counterstrikesharp/configs/plugins/WeaponPaints/WeaponPaints.json`

## Підтримка:

Створено за допомогою CS2 Server Builder веб-інтерфейсу.