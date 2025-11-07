from aiogram import Router, F, types
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from bot.api_client import create_incident, list_incidents, update_incident
import html as _html  # для экранирования текста

router = Router()

# ---------- FSM ----------
class NewIncident(StatesGroup):
    waiting_description = State()

class UpdateIncident(StatesGroup):
    waiting_id = State()
    waiting_status = State()

# ---------- Helpers ----------
def kb_main() -> types.ReplyKeyboardMarkup:
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="➕ Создать инцидент")],
            [types.KeyboardButton(text="📋 Список (все)"),
             types.KeyboardButton(text="🟢 Открытые")],
            [types.KeyboardButton(text="✏️ Обновить статус"),
             types.KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие…",
    )

def ikb_status_choices() -> types.InlineKeyboardMarkup:
    return types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🟢 open", callback_data="status:open"),
         types.InlineKeyboardButton(text="🟡 in_progress", callback_data="status:in_progress")],
        [types.InlineKeyboardButton(text="🔵 resolved", callback_data="status:resolved"),
         types.InlineKeyboardButton(text="⚫ closed", callback_data="status:closed")],
    ])

def ikb_list_filters() -> types.InlineKeyboardMarkup:
    return types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="Все", callback_data="list:0:*"),
         types.InlineKeyboardButton(text="🟢 open", callback_data="list:0:open"),
         types.InlineKeyboardButton(text="🔵 resolved", callback_data="list:0:resolved")],
        [types.InlineKeyboardButton(text="🟡 in_progress", callback_data="list:0:in_progress"),
         types.InlineKeyboardButton(text="⚫ closed", callback_data="list:0:closed")],
    ])

def ikb_pager(page: int, status: str) -> types.InlineKeyboardMarkup:
    prev_btn = types.InlineKeyboardButton(text="◀️", callback_data=f"list:{max(page-1,0)}:{status}")
    next_btn = types.InlineKeyboardButton(text="▶️", callback_data=f"list:{page+1}:{status}")
    return types.InlineKeyboardMarkup(inline_keyboard=[[prev_btn, next_btn]])

def fmt(i: dict) -> str:
    # Красивое оформление + экранирование описания
    emoji = {"open":"🟢","in_progress":"🟡","resolved":"🔵","closed":"⚫"}.get(i["status"], "⚪")
    desc = _html.escape(str(i.get("description", "")))
    return f"{emoji} <b>#{i['id']}</b> — {desc}  <i>({i['status']})</i>"

PAGE_SIZE = 7

# ---------- Start / Cancel ----------
@router.message(F.text.in_({"/start", "start"}))
async def start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 Привет! Я помогу зарегистрировать инцидент и следить за статусами.\n\n"
        "Доступные действия:\n"
        "• ➕ Создать инцидент — задам вопрос и оформлю запись\n"
        "• 📋 Список — покажу все/отфильтрованные инциденты\n"
        "• ✏️ Обновить статус — укажешь ID и выберешь статус",
        reply_markup=kb_main()
    )

@router.message(F.text.in_({"❌ Отмена", "/cancel"}))
async def cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Ок, отменил действие. Что дальше?", reply_markup=kb_main())

# ---------- Создание (FSM) ----------
@router.message(F.text.in_({"➕ Создать инцидент", "/new"}))
async def ask_description(message: types.Message, state: FSMContext):
    await state.set_state(NewIncident.waiting_description)
    await message.answer("📝 Опиши проблему одним сообщением.\n\nНапример: <i>Кофемашина сломалась</i>")

@router.message(NewIncident.waiting_description, F.text.len() > 0)
async def new_incident(message: types.Message, state: FSMContext):
    text = message.text.strip() or "Без описания"
    try:
        incident = await create_incident(text)
        await message.answer(f"✅ Создано: {fmt(incident)}", reply_markup=kb_main())
    except Exception as e:
        await message.answer(f"❌ Не удалось создать инцидент: <code>{_html.escape(str(e))}</code>")
    finally:
        await state.clear()

# ---------- Список (фильтры + пагинация) ----------
@router.message(F.text.in_({"📋 Список (все)", "/list"}))
async def list_all(message: types.Message):
    data = await list_incidents()
    if not data:
        await message.answer("Пока пусто. Нажми «➕ Создать инцидент».", reply_markup=kb_main())
        return
    page_items = data[:PAGE_SIZE]
    body = "\n".join(fmt(i) for i in page_items)
    await message.answer(
        f"📋 <b>Инциденты</b> (все) — показаны {len(page_items)} из {len(data)}:\n\n{body}",
        reply_markup=ikb_pager(0, "*"),
    )
    await message.answer("Фильтры:", reply_markup=ikb_list_filters())

@router.message(F.text == "🟢 Открытые")
async def list_open(message: types.Message):
    data = await list_incidents(status="open")
    if not data:
        await message.answer("Открытых инцидентов нет.", reply_markup=kb_main())
        return
    page_items = data[:PAGE_SIZE]
    body = "\n".join(fmt(i) for i in page_items)
    await message.answer(
        f"🟢 <b>Открытые</b> — показаны {len(page_items)} из {len(data)}:\n\n{body}",
        reply_markup=ikb_pager(0, "open"),
    )

@router.callback_query(F.data.startswith("list:"))
async def list_paged(cb: types.CallbackQuery):
    _, page_s, status = cb.data.split(":")
    page = max(int(page_s), 0)
    data = await list_incidents(status=None if status == "*" else status)
    total = len(data)
    start = page * PAGE_SIZE
    end = start + PAGE_SIZE
    page_items = data[start:end]
    body = "ничего нет на этой странице" if not page_items else "\n".join(fmt(i) for i in page_items)
    title = "все" if status == "*" else status
    await cb.message.edit_text(
        f"📄 <b>Инциденты</b> ({title}) — {start+1 if total else 0}-{min(end,total)} из {total}:\n\n{body}",
        reply_markup=ikb_pager(page, status)
    )
    await cb.answer()

# ---------- Обновление (FSM) ----------
@router.message(F.text.in_({"✏️ Обновить статус", "/update"}))
async def update_begin(message: types.Message, state: FSMContext):
    await state.set_state(UpdateIncident.waiting_id)
    await message.answer("Введите ID инцидента (например: <code>3</code>)")

@router.message(UpdateIncident.waiting_id, F.text.regexp(r"^\d+$"))
async def update_ask_status(message: types.Message, state: FSMContext):
    await state.update_data(incident_id=int(message.text))
    await state.set_state(UpdateIncident.waiting_status)
    await message.answer("Выберите статус:", reply_markup=ikb_status_choices())

@router.callback_query(UpdateIncident.waiting_status, F.data.startswith("status:"))
async def update_apply(cb: types.CallbackQuery, state: FSMContext):
    status = cb.data.split(":")[1]
    data = await state.get_data()
    incident_id = data.get("incident_id")

    result = await update_incident(incident_id, status)
    await state.clear()

    # 1) правим текущее сообщение без ReplyKeyboard
    if "detail" in result:
        await cb.message.edit_text("❌ Инцидент не найден.")
    else:
        await cb.message.edit_text(f"✅ Обновлено: {fmt(result)}")

    # 2) отдельным сообщением возвращаем Reply-клавиатуру
    await cb.message.answer("Готово. Что дальше?", reply_markup=kb_main())
    await cb.answer()

@router.message(UpdateIncident.waiting_id)
async def update_id_invalid(message: types.Message):
    await message.answer("Это не похоже на число. Введите ID, например <code>3</code>.")
