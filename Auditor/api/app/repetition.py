"""Account scoped, calendar-day SM-2 adaptation. Dates are Asia/Seoul (UTC+09)."""
from datetime import date, datetime, timedelta, timezone
from uuid import uuid4
from sqlalchemy import Table, Column, String, Integer, Date, DateTime, Boolean, ForeignKey, select, insert, update, text
from . import question_bank as b

schedule=Table('learner_card_schedule',b.md,
    Column('user_id',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),primary_key=True),
    Column('card_id',String(64),ForeignKey('bank_flashcard.id'),primary_key=True),
    Column('card_revision',Integer,nullable=False),Column('due_date',Date,nullable=False,index=True),
    Column('interval_days',Integer,nullable=False),Column('repetitions',Integer,nullable=False),
    Column('ease_x100',Integer,nullable=False),Column('lapses',Integer,nullable=False),
    Column('last_review',Date,nullable=False),mysql_charset='utf8mb4')
history=Table('learner_card_review_history',b.md,
    Column('id',String(36),primary_key=True),Column('user_id',String(36),ForeignKey('learner_user.id',ondelete='CASCADE'),nullable=False,index=True),
    Column('card_id',String(64),ForeignKey('bank_flashcard.id'),nullable=False),Column('card_revision',Integer,nullable=False),
    Column('at',DateTime,nullable=False),Column('rating',String(8),nullable=False),Column('applied',Boolean,nullable=False),
    Column('due_date',Date,nullable=False),Column('interval_days',Integer,nullable=False),Column('repetitions',Integer,nullable=False),
    Column('ease_x100',Integer,nullable=False),Column('lapses',Integer,nullable=False),mysql_charset='utf8mb4')

def local_day(utc:datetime)->date:
    return utc.replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=9))).date() if utc.tzinfo is None else utc.astimezone(timezone(timedelta(hours=9))).date()

def advance(old, rating:str, today:date, revision:int):
    """Hard=2, normal=4, easy=5. Early successful reviews do not advance the schedule."""
    if rating not in ('hard','normal','easy'):raise ValueError('rating')
    if old and old['card_revision']!=revision:old=None
    if old and today<old['due_date'] and rating!='hard':
        return {k:old[k] for k in ('card_revision','due_date','interval_days','repetitions','ease_x100','lapses','last_review')},False
    ef=old['ease_x100'] if old else 250
    lapses=old['lapses'] if old else 0
    reps=old['repetitions'] if old else 0
    # Do not repeatedly penalize identical hard ratings on the same calendar day.
    if old and rating=='hard' and old['last_review']==today and reps==0:
        return {k:old[k] for k in ('card_revision','due_date','interval_days','repetitions','ease_x100','lapses','last_review')},False
    if rating=='hard':
        ef=max(130,ef-32);reps=0;interval=1;lapses+=1
    else:
        reps+=1
        if reps==1:interval=3 if rating=='easy' else 1
        elif reps==2:interval=6
        else:interval=min(3650,max(1,(old['interval_days']*ef+50)//100))
        ef=min(350,ef+(10 if rating=='easy' else 0))
    return dict(card_revision=revision,due_date=today+timedelta(days=interval),interval_days=interval,repetitions=reps,ease_x100=ef,lapses=lapses,last_review=today),True

def apply(c,user_id,card_id,revision,rating,utc):
    where=(schedule.c.user_id==user_id,schedule.c.card_id==card_id)
    old=c.execute(select(schedule).where(*where)).mappings().first()
    result,applied=advance(old,rating,local_day(utc),revision)
    if applied:
        if old:c.execute(update(schedule).where(*where).values(**result))
        else:c.execute(insert(schedule).values(user_id=user_id,card_id=card_id,**result))
    c.execute(insert(history).values(id=str(uuid4()),user_id=user_id,card_id=card_id,at=utc,rating=rating,applied=applied,**{k:v for k,v in result.items() if k!='last_review'}))
    return {**result,'applied':applied}

def migrate_repetition(db):
    b.md.create_all(db)
    with db.begin() as c:c.execute(text("UPDATE schema_metadata SET version='0.7.0' WHERE name='auditor' AND version='0.6.0'"))
