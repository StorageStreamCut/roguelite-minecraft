package dev.lastcitadel.client;

import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

final class Words {
    private Words() {}

    static String partyHint(Member me, Phase phase, boolean leader, Panel panel) {
        if (me.classId().equals(EMPTY)) return "Выберите класс для забега";
        if (!me.ready()) return "Подтвердите готовность кнопкой «Я готов»";
        if (phase != Phase.READY) return "Ждём готовности остальных участников";
        if (!leader) return "Ждём старта от лидера";
        return panel == Panel.PORTAL ? "ПКМ по порталу  ·  Начать забег"
                : "Подойдите к порталу и нажмите ПКМ";
    }

    static String title(Panel panel) {
        return switch (panel) {
            case NONE -> "Последняя цитадель";
            case PARTY -> "Группа";
            case DIRECTORY -> "Игроки в цитадели";
            case CLASS -> "Выбор класса";
            case PORTAL -> "Зал порталов";
            case ROUTE -> "Выбор маршрута";
            case SHOP -> "Торговец";
            case REWARD -> "Выберите награду";
            case EVENT -> "Выбор действия";
            case RESULT -> "Итог забега";
            case TRAVEL -> "Переход";
            case ARMORY -> "Оружейная";
            case RELICS -> "Хранитель реликвий";
            case TAILOR -> "Портной";
            case CHALLENGES -> "Доска испытаний";
            case TRAINING -> ""; // Reserved v1 value. The yard has no station or title.
            case TAVERN -> "Таверна";
        };
    }

    static String name(ResourceLocation key) {
        if (key.equals(EMPTY)) return "Без класса";
        if (key.equals(KINGDOM)) return "Проклятое королевство";
        return switch (key.getPath()) {
            case "warrior" -> "Воин";
            case "ranger" -> "Следопыт";
            case "mage" -> "Маг";
            case "priest" -> "Жрец";
            default -> key.getPath().replace('_', ' ');
        };
    }

    static String difficulty(Difficulty mode) {
        return switch (mode) {
            case NORMAL -> "Обычная";
            case HARD -> "Высокая";
            case NIGHTMARE -> "Кошмар";
        };
    }

    static String node(NodeType type) {
        if (type == null) return "Неизвестный узел";
        return switch (type) {
            case BATTLE -> "Бой";
            case CHEST_BRONZE -> "Бронзовый сундук";
            case CHEST_SILVER -> "Серебряный сундук";
            case CHEST_GOLD -> "Золотой сундук";
            case MERCHANT -> "Торговец";
            case REST -> "Отдых";
            case EVENT -> "Событие";
            case MINIBOSS -> "Мини-босс";
            case FINAL_BOSS -> "Финальный босс";
        };
    }

    static String result(Result result) {
        return switch (result) {
            case OK -> "";
            case STALE -> "Данные обновились. Проверьте выбор.";
            case DUPLICATE -> "Запрос уже обработан.";
            case FORBIDDEN -> "Это действие вам недоступно.";
            case WRONG_PHASE -> "Сейчас это действие недоступно.";
            case NOT_FOUND -> "Предложение уже недоступно.";
            case NOT_READY -> "Ещё не все участники готовы.";
            case FULL -> "В группе нет свободных мест.";
            case NO_INVITE -> "Приглашение истекло.";
            case UNAVAILABLE -> "Недоступно. Повторите попытку позже.";
            case INVALID -> "Неверный выбор.";
            case TOO_FAR -> "Подойдите ближе к месту действия.";
            case NO_FUNDS -> "Недостаточно средств в общем кошельке.";
            case INCOMPATIBLE -> "Не подходит вашему классу или сборке.";
            case BUSY -> "Дождитесь окончания перехода.";
            case TIMEOUT -> "Время ожидания истекло.";
            case FAILED -> "Серверу не удалось выполнить действие.";
            case RATE_LIMIT -> "Слишком часто. Подождите немного.";
            case VICTORY -> "Победа";
            case DEFEAT -> "Поражение";
            case DISCONNECTED -> "Связь с группой потеряна.";
            case NO_CONTENT -> "На сервере нет доступного мира.";
            case NO_SPACE -> "Все арены заняты. Попробуйте позже.";
            case INVALID_ROOM -> "Не удалось подготовить безопасную арену.";
        };
    }
}
