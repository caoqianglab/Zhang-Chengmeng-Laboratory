"""Two language editions of a fixed, fictional adult questionnaire pretest panel.

The life sketches are authored scenarios, never response records. See docs/Pilot-profiles.md.
Within each row, paired text fields are Chinese followed by English.
"""

from pilot_portraits import BIOGRAPHIES, ROUTINES

REVISION = "CN-200-v5"

_IDENTITIES = {
    "w": ("feminine", "跨性别女性", "Trans woman"),
    "m": ("masculine", "跨性别男性", "Trans man"),
    "n": ("nonbinary", "非二元跨性别者", "Nonbinary trans person"),
    "q": ("nonbinary", "性别酷儿", "Genderqueer person"),
    "f": ("nonbinary", "性别流动者", "Genderfluid person"),
    "a": ("nonbinary", "无性别者", "Agender person"),
}
_REGIONS = {
    "A": ("Northeast", "东北", "Northeast China"),
    "N": ("North", "华北", "North China"),
    "E": ("East", "华东", "East China"),
    "C": ("Central", "华中", "Central China"),
    "S": ("South", "华南", "South China"),
    "W": ("Southwest", "西南", "Southwest China"),
    "X": ("Northwest", "西北", "Northwest China"),
}
_SETTINGS = {"U": ("urban", "城市", "City"), "T": ("town", "城镇", "Town"), "R": ("rural", "乡村", "Village")}
_SUPPORT = {
    "H": ("high", "支持较充分", "Reliable support"),
    "M": ("mixed", "支持因场景而异", "Uneven support"),
    "L": ("low", "可用支持少", "Little support"),
}
_EXPERIENCES = {"": "none", "P": "pressure", "C": "conversion", "I": "institution"}

# Stable ID, age, identity, region, setting, support, optional history, then the text pairs.
_CARDS = """\
P001|19wEUM|夜间自习室|Late study hall|大一住六人间，室友会代收包裹，视频问诊却找不到私密空间。|Five roommates help with parcels during the first year of college. Video visits lack a private corner.|慢热又好奇，愿谈日常，对可识别的细节惜字如金。|Slow to warm up, curious about routines, sparing with identifying details.
P002|22wSTLP|面点学徒|Pastry apprentice|按件领工钱，攒押金搬家。父母要求剪发才能继续住家里。|Paid by the piece and saving a rent deposit. Parents make a haircut a condition of staying home.|要强，讨厌被同情，常用开销和天数说明困难。|Proud and averse to pity, puts hardship in costs and days.
P003|24wWUH|字幕校对|Subtitle editor|靠远程接单供妹妹读书，姐妹俩和朋友轮流照顾老狗。|Freelance subtitling pays a sibling’s tuition. Friends share care of an ageing dog.|抠字眼又爱玩双关，选项差一个程度词也会停下来。|Playful wordsmith who pauses over even a small change in intensity.
P004|32nNUL|旧车翻新|Restoring cars|离婚后独居，车行旧档不断暴露旧名，正想换个行业。|Lives alone after divorce. Old names keep surfacing at the garage, prompting a career rethink.|务实寡言，区分已经发生的事和担心的事。|Taciturn realist, separates actual events from worries.
P005|20wCRH|村队守门员|Village goalkeeper|读完中职回乡管农机，队友凑车费去市里办事。|Returned from vocational school to maintain farm machinery. Teammates pool travel fares.|爱较劲也很护短，先讲自己能做什么再谈帮助。|Competitive and loyal, describes own efforts before help received.
P006|18nXTL|借来的手机|Borrowed phone|高中毕业找工，共用亲戚的手机，无法独立收验证码。|Job hunting after secondary school on a relative’s phone with no private access to codes.|谨慎怕麻烦，常把私事留到散步时再和可信的人谈。|Cautious and averse to fuss, saves private conversations for walks with someone trusted.
P007|23wEUMC|咖啡烘焙|Coffee roasting|家人曾安排以改变性别认同为目的的咨询。现在信任一位同事，仍回避心理服务。|Family arranged counselling to change gender identity. Confides in a coworker but still avoids mental health services.|外向却有明确界限，不愿复述会谈，能谈后来的影响。|Sociable with firm boundaries, discusses effects without recounting sessions.
P008|21wAUM|冰场售票|Ice rink tickets|冬天卖票夏天跑展销，医保随工作变动，靠合租伙伴提醒续费。|Seasonal ticket and exhibition work complicate insurance. A flatmate tracks renewals.|随和健忘，常靠季节定位事件，对精确日期很保守。|Easygoing and forgetful, recalls seasons more readily than dates.
P009|46mETH|家中书桌|Shared desk|成人自考后当会计，与伴侣错峰使用家里的书桌，孩子已上高中。|Qualified as an accountant through adult study. Shares a desk with a partner while raising a teen.|沉稳有条理，喜欢把家庭与个人支出拆开写。|Composed organiser who itemises household and personal spending separately.
P010|22qSUM|城际通勤|Intercity commute|每天跨城实习，穿工装通勤，到朋友家才换成喜欢的裙装。|Commutes in an internship uniform and changes into a favourite dress at a friend’s place.|对穿搭敏锐，反感把衣着直接等同性别，会补一句原因。|Style-conscious, challenges assumptions about gender from clothing with a short explanation.
P011|20wWRL|坡地茶园|Hillside tea plot|跟外婆种茶，信号只在院角稳定，想上网课学包装设计。|Grows tea with a grandparent. One corner has the signal needed for a packaging course.|害羞却很有主意，短句作答，碰到学习机会会细讲。|Shy but enterprising, terse until education comes up.
P012|23qEUH|合唱排练|Choir rehearsal|大学毕业进剧院做场务，团员会事先问节目单上希望用的名字。|Joined a theatre crew after university. Choir friends check the name to print in programmes.|热情善谈，爱用排练中的小事解释归属感。|Warm raconteur who explains belonging through small rehearsal moments.
P013|27wCUMP|租屋换锁|Changing the lock|靠维修电梯还贷，父母频繁上门逼相亲，一位邻居帮忙挡访客。|Services lifts to pay a loan. A neighbour intercepts parents pushing arranged dates.|警觉且独立，分得清有人帮忙与感到安全。|Watchful and independent, distinguishes practical help from feeling safe.
P014|19wNTM|驾校前台|Driving school desk|中专毕业排练车时段，学员常按电话里的声音猜称谓。|Schedules driving lessons after technical school. Callers guess forms of address by voice.|机灵，擅长用笑话化解尴尬，但不把玩笑当成同意。|Quick-witted, uses humour to defuse awkwardness without signalling consent.
P015|24mSUL|仓库盘点|Warehouse stocktake|劳务派遣进仓库，宿舍依证件安排，常向夜班换休息时间。|Agency warehouse job with dorms assigned from documents. Often trades rest breaks with night staff.|忍耐力强，习惯把重复的小摩擦合并描述。|Patient under strain, groups recurring slights into a pattern.
P016|21wEUMP|漫画连载|Serial comics|绘画专业休学接稿，家人停给生活费要求删去自画像，网上有固定读者。|On leave from art school. Family withholds living costs over a self-portrait. Regular readers buy commissions.|倔强浪漫，写感受爱用画面，收入估算留余地。|Stubborn romantic, describes feelings visually and qualifies income estimates.
P017|54wARH|林场家宴|Forest suppers|退休后回林场照看母亲，姐弟们每周聚餐轮班，镇上没有固定门诊。|Retired to care for a parent near woodland. Siblings coordinate shifts over dinner. No regular local clinic.|待人宽厚，爱从多年变化谈起，提醒自己切回最近几周。|Generous, inclined to compare decades before narrowing to recent weeks.
P018|18mWUM|新生选课|Course registration|刚进专科，在课堂用新名，校园系统与考试名单尚未同步。|New college student uses a chosen name in class while exam lists lag behind.|爱探索又容易紧张，逐一比较相邻选项再作决定。|Adventurous but easily rattled, compares adjacent choices carefully.
P019|22wXUH|轮椅修理站|Wheelchair repairs|用轮椅通勤，和社团朋友做维修志愿者，熟悉无障碍公交线路。|Commutes by wheelchair, volunteers with friends at a repair club and knows accessible bus routes.|有耐性，特别在意服务能否真正到达，爱列具体障碍。|Patient advocate, lists concrete obstacles to reaching a service.
P020|23mEUL|酒店换班|Hotel handover|异地做夜审，白天睡在合租房，醒来时挂号名额常已发完。|Hotel night auditor away from home. Appointment slots often fill during daytime sleep.|怕给人添负担，文字克制，按睡眠周期回忆一天。|Reluctant to impose, writes sparingly and counts days by sleep cycles.
P021|24aCUM|返工的陶杯|Reworked cups|陶艺课助教，手部旧伤影响接单，学生偶尔帮搬窑具。|A pottery assistant with a hand injury relies on students to move kiln gear.|追求完美，常回头修订先前的程度判断。|Perfectionist who revisits ratings for precision.
P022|19nSULP|车站寄存|Station lockers|家中搜查行李后把私人物件寄存车站，靠餐馆计时工过渡。|Stores belongings at a station after family searches. Hourly kitchen work pays the fees.|敏感果断，对监视问题直截了当，地点从略。|Sensitive and decisive, frank about surveillance but omits locations.
P023|31mNTH|育儿假期|Parenting breaks|小学教辅编辑，和伴侣分担接孩子，双方父母都帮忙。|Edits schoolbooks. A partner and both families share school pickups.|善协调，习惯把家人实际分担的事和登记的亲属称谓分开说。|A mediator who distinguishes everyday care from the relationship recorded on a form.
P024|20mEUM|羽毛球约局|Badminton doubles|寄宿学护理，打球时朋友按水平分组，实训却固定按性别分组。|Boarding nursing student. Friends pair by skill at badminton, training pairs by gender.|直爽较真，乐意对照不同场景里的同一件事。|Candid stickler, compares the same issue across settings.
P025|18nXRH|葡萄架下|Under the vines|高考后留在自家葡萄园，父亲帮试直播，邻里常来取货。全家轮用一部手机接订单，晚饭后能独用自己的旧手机。|Works at the family vineyard after exams. Father helps with livestreams. Neighbours collect orders. The family shares an order phone. An older personal phone is available after dinner.|爱热闹有点冒失，口语化作答，遇到金额会再核实。|Gregarious and impulsive, conversational until checking money figures.
P026|22wEULI|中断的学期|Interrupted term|曾被家人因性别表达强送封闭式“矫正学校”，学业中断。现做理货员，仍怕被要求交手机。|Family forced attendance at a closed “correction school” over gender expression, disrupting education. Now a shelf stocker, still fears phone confiscation.|警惕机构打听私事，谈到日常工作时更放松。|Wary of institutional enquiries into private matters. More at ease talking about everyday work.
P027|36mSUM|船厂午班|Shipyard midday|做焊接质检，有稳定合同，伙伴会代班，工作服更换空间难找。|Shipyard inspector with a steady contract and shift cover but little changing privacy.|重承诺且慢条斯理，按每班的实际情况估算频率。|Dependable and deliberate, estimates frequencies shift by shift.
P028|21wWTMP|山城译站|Local interpreter|给游客做口译，家里要求在亲戚面前隐瞒身份，搭档知道实情。|Interprets for visitors. Family insists on secrecy at gatherings. A colleague knows.|善察言观色，会解释同一称谓在方言中的含义。|Tactful observer, explains local meanings of forms of address.
P029|23wAUH|冷库排班|Cold storage roster|管冷链排班，带薪病假让复诊更容易，经理会私下确认称呼。|Coordinates cold storage shifts. Paid leave helps with follow-ups. Manager checks preferred address privately.|爽朗务实，主动区分政策承诺和实际兑现。|Cheerful pragmatist, distinguishes a policy from its delivery.
P030|20wEUM|校园广播|Campus radio|播音社做后期，喜欢自己的声音，却不愿语音资料被长期保存。|Edits campus radio, enjoys the sound of their voice but dislikes permanent voice archives.|自信又重边界，仔细区分录音与文字授权。|Confident with clear limits, distinguishes audio and text permissions.
P031|19wNTL|清晨报摊|Morning newsstand|辍学后替亲戚看摊，来客多是熟人，咨询常等到收摊。|Left school to run a relative’s stall. Waits until familiar customers leave to seek advice.|低调机警，遇到罕见经历倾向模糊时间。|Low-key and alert, blurs dates around unusual events.
P032|25wEUH|合居厨房|Communal kitchen|硕士毕业和三位好友共住，约定生病时轮流做饭。|After a master’s degree, shares a flat and sick-day cooking rota with three friends.|善于照料，爱区分给予的支持和收到的支持。|Nurturing, tracks help given separately from help received.
P033|24wSRM|渔港收货|Dockside deliveries|沿海村落收海货，收入看天气，远程伴侣每晚报平安。|Buys seafood in a coastal village. Weather drives income. A distant partner checks in nightly.|随遇而安，记得旺季每条船的到港时间，淡季作息跟着潮水走。|Easygoing, knows each boat’s arrival in peak season and follows the tides in the quieter months.
P034|21wCUMP|合约乐手|Session musician|兼职弹贝斯还助学贷款，父母要其辞演改行并恢复旧称。|Plays bass to repay student loans. Parents demand a career change and the old name.|爱冒险，谈舞台有激情，谈家里会突然简短。|Daring, expansive about gigs and abruptly terse about family.
P035|23wWUH|馆藏整理|Library collections|图书馆合同工，戴助听器，馆里实行文字交接，朋友陪同办事。|Library contractor using hearing aids. Handover is written, friends accompany errands.|细腻好学，特别留意电话和文字渠道差异。|Inquisitive and perceptive, distinguishes phone from written access.
P036|43wEUL|天台菜园|Rooftop garden|在城里独自照护失能父亲，种菜是每天难得的独处时间。|Sole carer for a disabled father. Gardening is a rare private moment.|责任心重，很少抱怨，愿把照护负担换算成时数。|Dutiful and undemonstrative, quantifies caregiving in hours.
P037|18mAUM|速滑训练|Speed skating|离开校队后准备单招，教练支持继续训练，报名表只有两项。|Preparing for college sports admissions with a supportive coach and a binary entry form.|好胜又敏锐，特别会追问资格限制的依据。|Competitive sceptic, questions the basis of eligibility rules.
P038|20nXTH|小镇邮路|Town mail route|替邮局跑固定路线，老客户用喜欢的称呼，家人帮忙照顾猫。|Delivers mail on a regular route. Clients respect chosen forms of address. Family helps with the cat.|恋旧念情，喜欢用具体的人情往来描述接纳。|Sentimental, expresses acceptance through everyday favours.
P039|22nEUM|插画毕业展|Illustration show|准备毕业展，导师尊重署名，但证书仍沿用旧资料。|Graduation show credits reflect a chosen name while certificates retain old records.|内省敏感，反复斟酌“被看见”与“被公开”的分别。|Reflective, weighs recognition against public disclosure.
P040|24qSUH|桌游主持|Games host|在书吧主持桌游夜，和社群伙伴建立轮流陪诊的小组。|Hosts bookshop games nights with a peer group that takes turns joining visits.|善破冰，愿给例子，提醒同伴经历不能算在自己身上。|Icebreaker, offers examples while keeping peers’ experiences separate.
P041|21qEUM|无声剪辑|Silent edits|白天上网课，夜里剪婚礼视频，常借耳机隔开宿舍噪声。|Online classes by day, wedding edits by night in a noisy dorm.|想象力旺盛，靠声音和场景回忆，遇到否定句会重读。|Imaginative, recalls scenes by sound and rereads negatives.
P042|23mNUHP|证件照背后|Behind ID photos|开照相工作室，父母否认身份，伴侣和好友一起筹款续租。|Runs a photo studio. Parents deny identity, partner and friends fund the lease renewal.|有韧性，认可经济帮助，也坚持评价是否被尊重。|Resilient, weighs respect separately from financial help.
P043|20mSTL|夜间渡口|Night ferry|在渡口搬货，住集体宿舍，工作群消息常覆盖重要提醒。|Loads ferries, sleeps in crew quarters and loses reminders in work chats.|性子急，碰到几条船同时靠岸，会跟工友分头核货。|Impatient when several boats dock at once, divides the cargo checks with coworkers.
P044|28mWUM|借调半年|Temporary posting|从县里借调到省城，熟悉的医生在老家，新同事不知情。|Transferred from a county for six months, leaving a trusted clinician behind. Coworkers are unaware.|善谋划，常按出发地与现居地分别解释可及性。|Strategic planner, distinguishes access at home from the current posting.
P045|24qERH|养蜂季节|Beekeeping season|农学毕业接手蜂箱，姑姑代接陌生电话，伴侣共同经营。|An agriculture graduate runs hives with a partner. An aunt screens unknown calls.|独立乐观，重视选择权，喜欢举实际协商的例子。|Independent optimist, illustrates choice through real negotiations.
P046|18nCUMP|复读寄宿|Exam retake|重读高三寄宿，家长以学费要求穿指定服装，同桌私下支持。|Boarding for a repeat school year. Parents tie fees to clothing rules. A deskmate offers private support.|羞于争执，能用很细的词区分愿意和不得不。|Conflict-shy, precise about willingness versus obligation.
P047|22mEUL|离岗间隙|Between jobs|试用期结束未获续约，储蓄够两个月，投简历时担心背景核查。|Contract ended after probation. Two months of savings remain amid worries about background checks.|冷静多疑，拒绝在原因不明时把失业归因于偏见。|Level-headed sceptic, avoids guessing why employment ended.
P048|37wXTH|磨坊账本|Mill accounts|替邻里管磨坊收支，户籍办事员愿意单独沟通，伙伴经常来访。|Keeps the mill books. Registry staff offer private appointments and friends visit often.|守信又风趣，爱报大概范围，避免透露别人的账。|Conscientious joker, uses ranges to protect others’ accounts.
P049|19wSUM|借来的礼服|Borrowed finery|参加职校技能赛，朋友借来合心意的礼服，带队老师坚持统一着装。|A friend lends a favourite outfit for a skills contest, but the teacher insists on uniforms.|爱美也顾全团体，常给互相冲突的感受各留一句。|Aesthetically minded team player, makes room for ambivalence.
P050|22nAUH|失物招领|Lost and found|在地铁服务台轮班，站长和同事会主动纠正乘客的误称。|Rotates through a metro desk where supervisors and peers correct mistaken forms of address.|热心而有分寸，会数清谁发起了帮助。|Helpful with tact, remembers who initiated support.
P051|24mETM|丝绸店面|Silk storefront|帮姑妈管网店退货，网上可用自选称呼，柜台顾客常问私事。|Handles returns for an aunt. Can choose an online name but faces personal questions at the counter.|圆融健谈，分别描述线上和面对面的自在程度。|Diplomatic conversationalist, rates online and in-person comfort separately.
P052|19wNRL|田埂信号|Field reception|休学返村帮父母灌溉，信号很差，怕联络老友时被邻居听见。|Home from school leave to help irrigate fields. Poor reception and neighbours limit private calls.|多虑又念旧，想联系与真正联系会分开算。|Wistful worrier, separates intended contacts from actual calls.
P053|26wEUHC|转诊信封|Referral envelope|曾被迫接受扭转咨询，朋友陪同后愿去全科门诊，仍会绕开转诊。|After coerced conversion counselling, sees a generalist with trusted friends but avoids referrals.|克制且注重程序，愿说明求助条件，回避咨询原话。|Reserved and procedural, describes terms for help while keeping past sessions private.
P054|23nWUH|城市观鸟|Urban birding|地理专业读研，朋友轮流带望远镜，组队远足会事先确认住宿。|Geography graduate student whose birding friends share optics and check lodging ahead.|安静专注，记录细致，倾向引用手记里的次数。|Quiet observer, cites counts from field notes.
P055|21mSTMP|舞台灯光|Stage lights|跟团跑演出，父母要求回乡订婚，团里一位前辈照应。|Tours with a stage crew. Parents demand an engagement back home. A senior colleague helps.|豪爽不拘小节，谈到婚事会认真界定自愿程度。|Free-spirited, becomes exacting about freedom to marry.
P056|20wCUH|小组作业|Team project|建筑系学生与同伴搭建模型，老师同意用常用名提交作业。|Architecture student builds models with peers. Tutors accept a chosen name for coursework.|善于协作但讨厌模糊分工，喜欢把支持来源列清。|Collaborative yet wary of blurred roles, lists sources of support.
P057|42wAUL|停业清仓|Closing sale|商场停业后在清仓，过去的同事搬走，担心再就业体检隐私。|Clearing stock after a mall closure. Colleagues moved away. New job health checks raise privacy worries.|倔强怕丢面子，用品味和习惯说事，少谈孤独。|Proud and guarded, conveys loneliness through changing routines.
P058|18mXUM|公交末班|Last bus|进城学汽修，住在亲戚家，错过末班车只能减少同伴活动。|Studies mechanics in town while staying with relatives. Last buses limit peer events.|重时间观念，善列行程，对错过的机会记得很清。|Punctual itinerary maker, recalls missed opportunities vividly.
P059|22wEULP|诊所候号|Clinic queues|家人查验手机支付账单，曾为此在候诊时临时离开。|Family audits phone payments, once prompting a departure from a waiting room.|对隐私代价敏感，会把预约、到场、实际就诊拆开。|Privacy-conscious, distinguishes booking, arrival and receiving care.
P060|23wSRH|花圃直播|Nursery broadcasts|在村里直播卖花，堂姐和合伙人帮忙过滤恶意留言。|Sells flowers by livestream. A cousin and business partner moderate hostile comments.|善调节气氛，愿意详细写自己采取的应对办法。|Adept at easing tension, describes coping efforts in detail.
P061|18mEUH|中学毕业册|Yearbook notes|刚毕业，好友另做了一页使用新名的毕业册，家里贴在客厅。|Friends remade a yearbook page with a chosen name. Family displays it at home.|感性珍视仪式，容易记住支持第一次出现的时间。|Sentimental about rituals, remembers first gestures of support.
P062|22wNULP|清晨送奶|Early milk round|做两份零工以免回家，家人威胁向房东公开隐私。|Works two casual jobs to live apart. Family threatens disclosure to the landlord.|行动派，惜时，倾向给最能代表当下的一例。|Action-oriented and pressed for time, picks one telling recent example.
P063|20mARM|温室试种|Greenhouse trials|随农技员实习，村口取药容易碰见熟人，朋友可代取快递。|Agriculture intern wary of familiar faces at pickup. A friend can collect parcels.|随和内敛，常在回答前衡量小地方的知情范围。|Amiable introvert, weighs who could know what in a small place.
P064|23wSUH|健身搭档|Training partners|在商圈做推拿，店内有独立更衣间，健身搭档愿调整时间。|Works at a massage studio with private changing rooms. Gym partners adapt their schedule.|精力旺盛，愿记录训练与休息，不愿推测健康原因。|Energetic logger of activity and rest, cautious about health explanations.
P065|39mETMP|琴行晚课|Music shop lessons|教成人钢琴，家人要求在亲友婚宴上扮回旧角色，伴侣理解。|Teaches adult piano. Relatives demand an old gender role at weddings. Partner understands.|有礼却固执，习惯交代哪些妥协是临时的。|Courteous yet stubborn, makes temporary compromises explicit.
P066|24wXUL|外卖取餐|Food pickups|短租换房频繁，平台头像核验几次失败，错过午间高峰。|Delivery work amid frequent short lets. Photo verification failures cost lunch shifts.|不服输，爱按失去的订单数估算影响。|Tenacious, measures disruption through missed orders.
P067|21nCUH|舞龙队鼓手|Festival drummer|在职校学电工，队里和家中都尊重自己的称呼，担心毕业分配。|Electrical trainee respected at home and in a festival team, unsure about job placement.|外向有号召力，能把现在的满意和未来忧虑说清。|Outgoing organiser, distinguishes present satisfaction from future concern.
P068|30wEUM|专利翻译|Patent translator|硕士后长期居家译稿，收入高但行业联系人很少知道身份。|Well-paid home translator with a master’s degree. Few professional contacts know about gender history.|理性谨慎，常指出题目缺失的时间或比较对象。|Analytical and circumspect, flags missing time frames or comparators.
P069|19wSTM|学徒宿舍|Apprentice quarters|跟师傅学理发，借住楼上，房费低但很难单独接电话。|Learns barbering and lives upstairs. Cheap lodging affords little phone privacy.|模仿力好，偏爱贴近日常用语的简短回答。|Keen ear for language, prefers concise everyday speech.
P070|22nWULP|搬家纸箱|Packing boxes|父母停供房租要求退社，正打包搬到临时床位。|Parents withdrew rent to force a club resignation. Packing for temporary lodging.|重情又怕欠人情，分清可以求助和愿意求助。|Loyal but uneasy about debts, separates available help from asking.
P071|21wNUH|博物馆讲解|Museum guide|读历史本科，常给访客讲展品，也有安静的同伴阅读小组。|History undergraduate leads tours and belongs to a quiet reading circle.|慢条斯理爱溯源，愿写称谓在不同时期的变化。|Patient historian, traces changes in preferred language over time.
P072|24nEUM|跨区借书|Cross-town loans|在郊区做程序测试，常借市中心阅览室上线上课程。|Software tester on the outskirts uses downtown reading rooms for online classes.|喜欢找反例，遇到全称判断会想起例外情况。|Enjoys counterexamples, tests absolute wording against exceptions.
P073|23nWTL|影楼散工|Studio day work|按天为影楼布景，换季收入锐减，错过几次自费咨询。|Day labour building photo sets. Seasonal income drops led to missed self-funded consultations.|怕冒险，比较价格很耐心，先算交通再算服务费。|Risk-averse comparison shopper, counts travel before service fees.
P074|47nSRH|河畔民宿|Riverside lodge|返村把祖屋改成民宿，成年女儿管预订，邻居常照应。|Turned an ancestral house into a lodge. An adult daughter handles bookings and neighbours help.|好客健谈，用代际差异说明家庭接纳的过程。|Hospitable storyteller, compares generations when describing family acceptance.
P075|18wCUMP|军训结束|After orientation|大专新生，家长要看每天穿着的照片，室友会帮挡镜头。|First-year college student. Parents demand daily clothing photos. A roommate shields the camera.|怕冲突又善应变，愿写小策略，回避可辨认的照片。|Conflict-averse improviser, shares practical tactics while withholding images.
P076|20wEUM|宠物寄养|Pet boarding|在宠物店照顾老年猫，周末很难请假，工作日能调班。店里喂药提醒随时会响，休息日常独自过一下午。|Cares for older cats. Weekend leave is scarce but weekdays flexible. Medication reminders interrupt shop routines. Often spends an afternoon alone on days off.|细心感性，常用照顾宠物的安排来回忆自己的生活。|Tender and attentive, anchors personal recall in pet routines.
P077|35wNTL|空置店铺|Vacant shop|经营的小吃店歇业，朋友四散，欠款让重新开张遥遥无期。|Snack shop closed and friends scattered. Debt delays reopening.|自尊心强，账本记得仔细，跟熟人也很少谈欠账数目。|Proud and meticulous about accounts, rarely discusses amounts owed even with friends.
P078|22mAUH|雪地摄影|Snow photography|做婚礼副摄影，同行共享客源和器材。周末要随时接单，平日独自在家修图，遇到新软件常自己试用。|Assists at weddings. Fellow photographers share referrals and kit. On call at weekends. Edits pictures alone at home on weekdays and experiments with new software.|大胆直率，重视同行推荐，区分一次邀约和长期合作。|Bold and direct, separates one referral from an enduring partnership.
P079|19mXRM|赶集搭车|Market lifts|帮家里编织毯子，赶集时搭邻车，进县城办证受班次限制。|Weaves rugs at home and shares market rides. Transport limits trips for paperwork.|安静务实，先说路程，再谈办事难度。|Quiet pragmatist, explains distance before administrative friction.
P080|23wSUHP|夜跑路线|Night running|父母要求断开社群联系，已独居，跑团和同事轮流陪夜跑。|Parents demand a break with peers. Lives independently with colleagues and club friends joining runs.|自律好胜，喜欢用连续做成的事情讲掌控感。|Disciplined competitor, expresses agency through sustained habits.
P081|26mEUM|线上售后|Remote returns|居家做客服，来电多时很难休息，有一个互相换班的朋友。|Home support agent with few breaks at peak times. Trades shifts with one friend.|共情细致，喜欢把情绪波动和疲劳分开。|Empathetic, separates mood shifts from fatigue.
P082|18nXULP|行李未拆|Still unpacking|父母以断绝联系阻止入学后更名，在校园还没交到朋友。|Parents threaten estrangement over a name change at college. No close friends yet.|寡言而果敢，清楚自己希望被怎样称呼，和新同学相处还在摸索。|Quiet and resolute, knows the name to use but is still getting to know classmates.
P083|23mCTH|饼店订单|Bakery orders|和对象接生日蛋糕订单，家里出资买烤箱，允许自由排班。|Makes birthday cakes with a partner using a family-funded oven and flexible schedule.|心细又有生意头脑，乐意按订单周期举例。|Meticulous entrepreneur, illustrates patterns through order cycles.
P084|21wEUM|法语角|Language exchange|外语系学生，交换生伙伴尊重称谓，实习登记常要求改回旧名。|Language student respected by exchange partners but asked for an old name at internships.|开朗爱争辩，主动指出翻译里的歧义。|Cheerful debater, calls out ambiguities in translation.
P085|33wWUH|复健泳道|Recovery swims|伤后重返泳池，伴侣和教练协助安排单独换衣，工资稳定。|Back in the pool after injury. Partner and coach arrange private changing. Steady income.|坚韧但不逞强，精确描述能力边界。|Persistent without bravado, precise about functional limits.
P086|24fSUL|下班电台|After-hours radio|商场保安下班听广播解闷，在新城市几乎没有可倾诉的人。|Mall guard listens to radio after work with few confidants in a new city.|爱听少说，日常问题简单作答，陪伴话题会多写。|Listener of few words except on companionship.
P087|20wNRMP|乡间画板|Village sketchbook|在家准备美术统考，家人想把画稿里的自我形象删掉，老师偷偷保留。|Art exam candidate whose teacher saves self-portraits the family wants removed.|执拗珍惜作品，善用创作说明不愿放弃的东西。|Protective of creative work, explains priorities through artwork.
P088|51wEUH|再读夜大|Evening college|孩子离家后读夜大，同学陪着更新档案，退休金够用。平时在家用电脑查资料，课件里的新词会记下留到课后讨论。|Returned to evening college after the children moved out. Classmates help with records. Pension covers expenses. Uses a home computer and notes new terms for discussion after class.|从容重细节，愿意修正早年的用词。|Unhurried and precise, willing to revise earlier terminology.
P089|19qSTM|修表柜台|Watch repairs|拜师学修表，住店里隔间，导师同意用昵称，客户常追问来历。|Watch apprentice living in a partitioned room inside the shop. Mentor accepts a nickname that customers question.|惜字如金，更愿谈实际行为而非他人意图。|Economical with words, favours observed actions over motives.
P090|22nCUH|天文社团|Astronomy club|资助读理工本科，社团安排夜间结伴回校，辅导员允许灵活调宿。|Engineering student on aid. Club walks back in pairs and an adviser allows room changes.|冷静爱验证，以实际可用的安排判断安全。|Methodical fact-checker, evaluates safety through workable arrangements.
P091|22wNTLC|成人复学|Back to study|曾被送去扭转性别认同的咨询，后来退学。复学后听到“评估”仍会紧张。|Left school after forced gender conversion counselling. Back in class, the word “assessment” still causes unease.|慢热敏锐，很在意能否中途退出，不愿给创伤细节。|Perceptive but slow to trust, checks exit options and protects traumatic details.
P092|28wATH|小城排球|Town volleyball|体育用品店合伙人，队友会商量出行住宿，家人也常到场。|Sports shop partner whose volleyball team discusses lodging. Family attends games.|乐观外向，习惯写自己如何提出需求。|Optimistic extrovert, recounts how requests were voiced.
P093|24wNUMP|实习答辩|Placement review|研究生实习临近结束，父母催回乡相亲，导师愿意介绍工作。|Graduate internship ending. Parents press for matchmaking back home. A mentor offers job leads.|有抱负也犹豫，分开写自己的计划和家中安排。|Ambitious yet hesitant, separates personal plans from family arrangements.
P094|20wWRM|村道修缮|Village roads|中职后跟队修路，住在村里，工友送过一次急需的物资。|Vocational graduate repairing roads from a village base. A coworker once delivered urgent supplies.|讲义气重事实，不把偶尔援手算成稳定保障。|Loyal and literal, distinguishes a single favour from reliable help.
P095|30wSUM|社区厨房|Neighbourhood kitchen|在社区做营养配餐，熟悉低价食品渠道，担心同业看到问卷。|Plans community meals, knows affordable suppliers and worries peers might see responses.|审慎善算，会约略报数以免工作点被认出。|Prudent estimator, rounds figures to obscure the workplace.
P096|18mEUH|新鞋上场|First performance|高中毕业进街舞团，家里支持演出，朋友支持自由搭配裙裤。|Joined a dance crew after school. Family backs performances and friends support varied outfits.|大胆爱表现，能说清舞台造型和日常表达的区别。|Expressive risk-taker, separates stage styling from everyday expression.
P097|23nXTL|药房值夜|Pharmacy nights|在连锁药店试岗，熟人常来买药，下班只能独自赶早班车。|Trial shifts at a pharmacy frequented by acquaintances. Returns alone on the first bus.|沉着防备，尽量不把工作接触写成个人就医。|Composed and wary, separates customer encounters from personal care.
P098|45wNULP|临时沙发|Borrowed sofa|向家人坦白后被要求搬走，暂住工友沙发并处理房贷。|Asked to move out after disclosure. Sleeps on a coworker’s sofa while managing mortgage payments.|倔强不服软，强调暂住不能算有稳定住所。|Defiant, distinguishes temporary shelter from settled housing.
P099|21wEUH|演出服装|Costume workshop|学服装制版，师姐互换面试经验，母亲帮找衣料。宿舍四人合住，常比室友早起，用自己的手机读长文。|Studies pattern cutting. Senior students share interview advice and mother sources fabric. Shares a dorm with three others. Reads long articles on a personal phone before roommates wake.|耐心爱琢磨，常从衣物合身与否讲舒适感。|Patient experimenter who describes comfort through fit.
P100|19mWUM|共享充电|Shared power|勤工助学管校园充电柜，课间借办公室给异地朋友发消息。|Looks after charging lockers on campus aid. Borrows office space to text distant friends.|独处自在，强调联络少和感到孤单各有含义。|Content alone, distinguishes limited contact from loneliness.
P101|21wETL|学费缓交|Deferred tuition|职业学院缓交学费，周末进店促销，社团聚会常因费用错过。|Vocational student on deferred fees. Even with weekend retail shifts, often misses club outings due to cost.|敏感节俭，以可支配的钱衡量参与难度。|Frugal and sensitive, thinks about participation in disposable income.
P102|22fNUH|音乐节志愿者|Festival crew|志愿搭建音乐节无障碍专区，老友会一起复盘并陪同返程。现场靠对讲机协调，手机常没信号。回家后才整理当天的记录。|Helps build accessible festival areas. Old friends debrief and travel back together. Often lacks mobile reception on site and uses a radio. Sorts the day's notes at home.|善组织，留意标识和工作人员态度的落差。|Organised, notices gaps between signage and staff conduct.
P103|34mCULP|撤回的请帖|Withdrawn invitation|家人因其性别表达撤回婚宴邀请。工作稳定，情绪上无人可谈。|Relatives revoked a wedding invitation over gender expression. Stable job, no confidant.|克己自律，擅长描述外在事件，少谈委屈。|Self-controlled, describes incidents more freely than hurt.
P104|20wXUM|校外实训|Field placement|学口腔技工，实训名单用旧资料，带教老师愿意私下解释。|Dental technician trainee with outdated placement records. A supervisor offers to explain in private.|温和认真，喜欢说明纠正错误要经过多少人。|Gentle and earnest, counts how many people a correction requires.
P105|23qSRH|塘边夜灯|Pond lights|经营家里鱼塘，邻居和伴侣轮流守夜，偏爱宽松日常穿着。|Runs a family fishpond. Neighbours and partner share night checks. Prefers loose clothing.|大方直接，谈身体活动时爱按白班夜班拆开。|Open and direct, describes activity by day and night shifts.
P106|38wEUM|出租车交接|Taxi changeover|和朋友轮班开出租车。车队财务按证件名结算，常客平日只用自选称呼。交班后两人一起核账。|Shares taxi shifts with a friend. Fleet payroll uses a legal name. Regulars use a chosen name. Both drivers check the figures together at handover.|健谈但严谨，愿说清熟客和陌生人的不同反应。|Talkative yet rigorous, compares familiar riders with strangers.
P107|19aAUH|鼓楼排戏|Rehearsal loft|戏曲学校学生，师友共同调整化妆间安排，家中支持继续学戏。|Opera student whose teachers and peers rearranged dressing space with family support for study.|热爱传统又敢质疑，区分角色扮演和个人身份。|Loves tradition yet questions it, separates performance from identity.
P108|24wWULP|合同到期|Contract expiry|外包合同即将结束，父母要求放弃现有称谓才愿意帮忙找工。|Outsourcing contract ending. Parents condition job leads on abandoning a chosen name.|忧虑却重原则，会写明拒绝帮助的条件。|Anxious but principled, explains when help must be declined.
P109|41wETH|门前茶桌|Tea at the door|夫妻共同经营小超市，邻居常来喝茶，双方家人分担照料老人。|Runs a grocery with a spouse. Neighbours visit and extended family shares elder care.|热心讲情分，喜欢从谁愿意长期在场谈信任。|Community-minded, judges trust by who keeps showing up.
P110|18qNTM|考试接送|Exam transport|读中专准备资格考试，亲戚愿意接送，却常替自己回答问题。|Technical student preparing for certification. Relatives offer rides but answer on their behalf.|温顺中有主见，强调由谁做决定。|Mild but opinionated, attentive to who makes decisions.
P111|20nEUM|远程测试|Remote testing|大学里兼职测游戏，网络上能自由选择形象，现实里只告诉室友。|Tests games at university. Free to customise avatars, open only with a roommate offline.|喜欢实验，主动说明虚拟表达和现实处境的不同。|Experimental, highlights differences between avatars and daily circumstances.
P112|27mSUH|手语读书会|Signing circle|在印厂排版，以手语为主，伴侣和几位同事都能直接交流。|Print typesetter communicating primarily in sign with a partner and several colleagues.|坦率重平等，敏锐区分有人代答和自己表达。|Forthright egalitarian, distinguishes self-expression from proxy answers.
P113|24wCUM|短剧场记|Script continuity|剧组临时工，跟组住酒店，导演尊重用名，前台登记常要解释。|Temporary film crew member. Director respects a chosen name. Hotel desks need explanations.|记忆力强，擅长按时间顺序列出多次遭遇。|Sharp recall, reconstructs repeated encounters in sequence.
P114|19wARLP|包地务农|Leased fields|放弃外出求学帮家中种地，父母检查衣柜，缺乏独立收入。|Stayed home to farm instead of studying away. Parents inspect clothes. No independent income.|压抑而坚决，愿谈资源限制，保护具体穿着细节。|Subdued yet firm, discusses resources while protecting clothing details.
P115|23mEUM|舞室镜墙|Studio mirrors|教儿童跳舞，愿意公开常用名，但不愿被学员家长拍进短视频。|Dance instructor comfortable sharing a name but wary of parents filming lessons.|活泼有分寸，特别注意同意的对象和用途。|Lively with boundaries, distinguishes audiences and intended uses of consent.
P116|57nNTH|花鸟市场|Bird market|曾经营复印店，现靠积蓄和零工度日，有几位棋友相伴。|Former copy-shop owner living on savings and casual work with regular chess friends.|达观慢热，重视平常见面的频率胜过口头承诺。|Philosophical and slow to warm, favours regular company over promises.
P117|21nXUL|电话催单|Order calls|物流实习每天接催单电话，因声音被投诉，无固定带教。|Logistics intern handling delayed orders. Customers complain about voice. No regular mentor.|不轻易示弱，愿列具体投诉，拒绝猜测未说出口的评价。|Stoic, lists explicit complaints without speculating on unspoken judgements.
P118|18wWUH|桥下滑板|Skate park|升学间隙和朋友修滑板，家里允许自由换发型，正计划异地读书。|Repairs boards with friends between schools. Free to choose hairstyles and planning to study away.|爱新鲜且坦然，承认对未来城市还不了解。|Novelty-seeking and candid about uncertainty in a new city.
P119|29wERMP|返乡照护|Homecoming care|回农村照顾祖辈，亲属要求避开家族活动，一位表亲常来替班。|Returned to village elder care. Relatives exclude them from gatherings, one cousin offers respite.|忍让念情，会分别评价每个家庭角色。|Forbearing and affectionate, evaluates family members separately.
P120|22aSUM|烘干房|Laundry room|在洗衣房上班，熟悉防护服尺码，通常靠换班就医。|Laundry worker familiar with protective clothing sizes, relies on swaps for appointments.|干练不爱夸张，愿用实际等待的班次数说明延误。|Efficient and understated, measures delays in shifts waited.
P121|19nNUM|二手课本|Used textbooks|读大一靠转卖课本补贴餐费，室友共用快递地址，偶尔取错。|First-year student selling used books for meals. Shared delivery addresses cause parcel mix-ups.|精打细算又怕麻烦，偏爱直接回答成本问题。|Thrifty and hassle-averse, concise on costs.
P122|32mWUHP|交接病历|Changing practices|家人曾要求停止就诊，如今有伴侣和同事陪同转到新门诊。|Family once demanded a halt to care. Partner and colleagues now help with a clinic transfer.|独立果断，善于区分以前的压力和眼下的选择。|Decisive and independent, separates past pressure from current choice.
P123|21mEUM|雨天快递|Rain deliveries|骑车兼职跑腿，膝伤后怕爬楼，站长尽量安排低层订单。|Part-time bicycle courier. After a knee injury a dispatcher prioritises low floors.|乐观好动，喜欢按好天气和坏天气报告活动量。|Active optimist, reports activity by weather.
P124|24nSUM|编程面试|Coding interviews|自学编程准备跳槽，线上面试顺畅，线下证书核查需要额外解释。|Self-taught coder changing jobs. Smooth online interviews give way to questions over certificates.|进取爱动脑，认真标注每个环节的差异。|Ambitious problem solver, distinguishes each stage of a process.
P125|36fCUM|家校联络|School messages|照顾继子，老师私下尊重称呼，家长群常用固定的父母称谓。放学后陪孩子用家中平板练习，孩子睡后才有空处理自己的事。|Cares for a stepson. The teacher respects a chosen name in private. Parent chats use fixed titles. They practise together on a family tablet after school. Personal errands wait until bedtime.|克制体贴，先听孩子怎么想，再一起商量。|Considerate and reserved. Listens to the child before making plans together.
P126|18mATL|外出试工|First trial shift|职高毕业独自去镇上试工，按日结算，晚上很难找到回程车。|Vocational graduate on daily pay during a town job trial with scarce evening transit.|踏实胆小，遇到陌生术语宁愿说不懂。|Diligent and timid, readily admits unfamiliar terminology.
P127|20wERHP|乡里乐队|Village band|家人反对公开唱歌，乐队和村里朋友却凑钱租了排练室。|Family objects to public singing. Bandmates and village friends funded rehearsal space.|执着热烈，会区分缺少认可和缺少资源。|Passionate and persistent, separates recognition from resources.
P128|49wXUM|同事聚餐|Colleague dinners|长期从事工程监理，收入稳定，迁居后很少有能推心置腹的同事。|Experienced site supervisor with a steady income but few confidants after relocation.|社交熟练而心思细密，不把礼貌往来算成亲密关系。|Socially adept but discerning, distinguishes courtesy from intimacy.
P129|23nEULP|独立账户|Separate accounts|家人要求上交实习工资，自己在攒看病路费，一直推迟预约。|Family demands internship pay. Saving travel money for care while delaying a booking.|焦虑又能忍，细分想预约、能预约和已预约。|Anxious yet patient, distinguishes intent, opportunity and booking.
P130|22qSTH|轮渡时刻|Ferry timetable|在海岛旅店做前台，团队按船期安排调休，朋友帮预订住宿。|Island inn receptionist whose team plans leave by sailings. Friends arrange lodging.|随和守时，善于描述服务时间与交通的配合。|Agreeable and punctual, explains how services align with transit.
P131|24mEUM|听书通勤|Audiobook commute|低视力数据录入员，靠读屏完成表格，偶尔求助同事看图片。|Low-vision data clerk using a screen reader and occasional help with images.|喜欢独立解决问题，特别指出不能自主完成的步骤。|Self-reliant troubleshooter, names steps that require assistance.
P132|18wNRMP|家里的裁缝机|Home sewing|在家缝补换零用钱，亲属要其换回旧发型，姐姐偶尔替自己说话。|Mends clothes for pocket money. A sister sometimes intervenes when relatives demand an old hairstyle.|柔和而有底线，愿谈选择被限制，不详述争执。|Gentle with firm limits, describes restrictions without detailing arguments.
P133|53wSUH|夜市收摊|Market closing|和多年伴侣经营夜摊，朋友帮忙保管物品，白天固定去公园锻炼。|Runs a night stall with a long-term partner. Friends store supplies. Exercises daily in a park.|爽快讲信用，爱从多年保持的习惯谈稳定感。|Straightforward and dependable, illustrates stability through lasting habits.
P134|20mXUL|学籍迁转|Student transfer|转学后社交圈断开，证明材料来回寄送，担心旧记录外泄。自用手机有锁，打印材料却得在校外公用电脑上登录邮箱。|A school transfer disrupted friendships. Mailing certificates repeatedly raises disclosure fears. Has a locked phone but must sign in to email on a shared computer at a print shop.|拘谨仔细，会留意被看见的可能性与实际泄露的区别。|Cautious detail keeper, separates exposure risk from confirmed disclosure.
P135|23mCTH|球拍穿线|Racket stringing|在县城开小修理摊，球友介绍生意，父母认可自选姓名。|Runs a small repair stand. Players bring referrals and parents respect the chosen name.|乐观讲实效，偏爱描述别人做了什么。|Practical optimist, focuses on concrete acts of support.
P136|27qAUM|雪后公交|After the snow|做出纳，在城市边缘租住，严冬出行依赖亲戚偶尔接送。|Cashier on the outskirts, sometimes reliant on rides from relatives in winter.|谨慎重承诺，计算预约爽约时会说明天气因素。|Careful about commitments, accounts for weather in missed visits.
P137|22nWULP|独居试水|First solo lease|离开限制外出的家后第一次独租，房东要求提供家人电话。|First solo lease after family restrictions on leaving home. Landlord requests a family number.|戒备却期待改变，自由书写时回避联系方式。|Guarded yet hopeful, avoids contact details in free text.
P138|19nEUM|专科训练营|Skills bootcamp|学网络维护，获奖学金。项目组仍按二元性别分工。组员轮用机房终端，自己的电脑只在宿舍用，常查技术手册解决问题。|Network maintenance student on scholarship. Team projects assign roles by binary gender. Shares lab terminals, keeps a personal computer at the dorm and often consults technical manuals.|自信有批判性，会把机会数量和公平程度分开。|Confident critic, distinguishes the number of opportunities from fairness.
P139|40nNTH|镇上剧团|Town troupe|白天修音响，晚上和伴侣组织业余剧团，朋友可帮忙照看家中老人。|Repairs audio gear and runs a troupe with a partner. Friends offer elder care.|幽默健谈，愿用小故事解释为何接受或拒绝帮助。|Humorous raconteur, explains accepting or declining help through anecdotes.
P140|21wSUM|共享工位|Shared workstation|自由撰稿用共享工位，某些系统自动显示付款人姓名，需借私人设备。|Freelance writer at a shared desk. Billing names sometimes appear, prompting use of a private device.|文字敏锐，愿详细写明什么信息在何处可见。|Linguistically precise, details which information is visible where.
P141|23mWTH|乡镇牙模|Dental casts|做义齿模型，合作诊所愿意提前解释流程，两位朋友常结伴进城。干活时手套会沾上粉尘，午休会独自到院里打电话。|Makes dental casts. A partner clinic explains visits ahead. Two friends share city trips. Gloves get dusty at the bench. Takes calls alone in the courtyard over lunch.|手巧有耐性，偏爱逐步说明哪处沟通最有用。|Dexterous and patient, specifies which explanation helped at each step.
P142|29wEUM|夜间实验室|Night lab|读博做材料实验，仪器预约挤占睡眠，只有一位同门知道身份。|Doctoral materials researcher. Lab bookings cost sleep. One peer knows their identity.|自律而敏感，会说明最近一周是否反常。|Disciplined and sensitive, flags atypical weeks.
P143|18wCRLP|果树修枝|Pruning fruit trees|在家修枝换学费，亲属拒绝按常用名寄信，准备外出学技术。|Prunes trees for tuition. Relatives refuse a chosen name on mail. Plans vocational study away.|沉默又坚定，愿意列出离家需要的实际条件。|Taciturn but resolute, lists practical conditions for moving out.
P144|24mNUH|手工装订|Hand binding|学文物修复后从事书籍装订，师友帮忙准备新岗位的作品集。|Conservation graduate binding books. Mentors and friends help assemble a portfolio.|细致念旧，喜欢为变化标清先后顺序和触发点。|Meticulous and nostalgic, identifies turning points in order.
P145|20wSUM|合租阳台|Balcony space|进城做园林养护，和人合租，在阳台打私人电话但隔音很差。|Urban landscape worker sharing a flat. Balcony calls carry through thin walls.|善观察而不爱解释，常用环境条件侧面表达顾虑。|Observant and understated, conveys concerns through surroundings.
P146|39wXUL|延期出差|Postponed visit|独立接工程审计，出差常遇临时改签，慢性疼痛复查一再推迟。|Independent auditor whose changing itineraries repeatedly defer chronic pain reviews.|要强务实，习惯用被打乱的行程衡量负担。|Driven realist, measures burden by disrupted plans.
P147|22wEUHP|户外写生|Open-air painting|父母拒绝参加改用新名的画展，导师和室友共同到场支持。|Parents boycott a show credited to a chosen name. Tutor and roommates attend together.|爱表达又记恩，能同时谈喜悦和失落。|Expressive and appreciative, makes room for joy and loss together.
P148|31nATH|排练室钥匙|Practice room key|青少年活动室管理员，与伴侣同住，家中理解服饰风格随场合变化。|Youth centre caretaker living with a partner. Family understands varying styles of dress.|豁达重隐私，愿讲自身变化，绝不代年轻人发言。|Open-minded and discreet, discusses personal change while protecting young visitors.
P149|19nEUL|清晨护工|Early care shift|护理员刚上岗，工作时无法看手机，求助消息往往隔天才读。|New care aide unable to check messages during shifts. Help requests often go unread overnight.|腼腆有耐力，以真正得到回应的时间回忆等待。|Shy and enduring, measures waiting by when a reply actually arrives.
P150|21mCTM|流动戏台|Travelling stage|跟家乡剧团做服装管理，在镇上暂住，不同场地的换衣条件相差很大。|Handles costumes for a touring company based temporarily in town. Changing facilities vary widely.|善变通却不爱概括，倾向分场地讲述。|Adaptable, resists generalisation and describes venues separately.
P151|21nEUM|末班渡船|Last ferry|在江两岸上课和兼职，赶不上末班船时能借宿朋友家，固定时间的活动很难参加。|Classes and shifts are across a river. A friend offers a bed after the last ferry, but fixed meetings are difficult.|重实际，会按交通时间区分“有服务”和“去得了”。|Pragmatic, distinguishes a listed service from one reachable in time.
P152|28nNULP|合租公约|House rules|和同事合租，家人以断供房租要求搬回去。卧室隔音差，接电话很不自在。|Shares a flat with coworkers. Family threatens to withdraw rent support unless they move home. Thin walls make calls uneasy.|说话直接，能区分经济独立和居住隐私。|Plain-spoken, distinguishes financial independence from privacy at home.
P153|19qCTH|河堤跑团|Riverside runners|跑团接受自选称呼，比赛报名需出示证件。常和队友共看训练记录，报名手续自己办，关心参赛名单的查看范围。|The running club accepts a chosen name. Races require ID. Often reviews training logs with teammates but handles registration alone and checks who can view the roster.|性格外向，对公开和私下的互动感受不同。|Outgoing, sees public and private interactions differently.
P154|23nWULC|旧预约单|Old appointment slip|曾在不知情下被带去接受扭转咨询。如今能自己预约，但面对一开始就索要家庭联系方式的表格仍会迟疑。|Was taken to conversion counselling without advance knowledge. Now books independently and hesitates when forms begin by asking for family contacts.|先核实保密规则，愿意谈当下，过去的经历有些不想展开。|Checks confidentiality first. Comfortable discussing the present, selective about the past.
P155|24aSRM|潮汐表|Tide chart|在沿海村庄照看养殖塘，繁忙时间随潮水变化。村医熟悉家里人，想在别处做常规检查。|Tending ponds in a coastal village means shifting hours with the tide. The local clinician knows the family, so a different clinic is preferable.|慢热，遇到“通常”会回想不同潮期。|Reserved, considers how routines vary with the tides.
P156|34mAUM|字幕组夜班|Subtitle nights|白天校对货单，晚上与线上友人修订电影字幕。长期偏头痛时屏幕阅读吃力。|Proofreads invoices by day and edits film subtitles with online friends at night. Migraines sometimes make screens difficult to read.|讲究字义，会留意选项之间有没有空档。|Attentive to wording and gaps between response options.
P157|20mXTLP|寄存柜钥匙|Locker key|在镇上读职校，家人检查包裹和消费记录，只能把私人物品寄放在同学处。|Studies at a vocational school in town. Family checks of purchases and parcels mean a classmate stores personal belongings.|处事谨慎，和同学交接物品时会先看看周围有谁。|Cautious, checks who is nearby when collecting belongings from a classmate.
P158|22wEUH|安静场次|Quiet screenings|与社团一起办低刺激电影放映，伙伴会留出休息区。喜欢结伴出门，但嘈杂场所容易疲惫。|Organises low-sensory film screenings with a group that sets aside a quiet space. Likes company but tires in noisy venues.|观察敏锐，会区分对活动感兴趣和能否全程参与。|Observant, separates interest in an event from capacity to stay throughout.
P159|46nCRL|接送班车|School shuttle|照料两位长辈，还要接送孩子。出村办事一趟往往得找人替班，线上咨询更现实。|Cares for two older relatives and manages school pickups. Travel needs a substitute caregiver, making online consultations more feasible.|习惯做计划，时间开销会算上往返和安排替班。|Methodical, includes travel and arranging cover in estimates of time.
P160|18wSUM|借来的镜头|Borrowed lens|刚离家学习摄影，社团愿意借器材，但把活动照片发到公开账号前未必征求同意。|Recently left home to study photography. The club lends equipment but sometimes posts event pictures without asking.|喜欢尝试新事物，在意参与和公开露面能否分开选择。|Adventurous, values separate choices about participation and publicity.
P161|25wXUM|晚点公告|Delay notices|站内做客运引导，轮班导致休假分散。两位老友在外地，支持来自偶尔的长谈。|Directs passengers at a station with scattered days off. Two old friends in distant cities offer occasional long conversations.|言简意赅，区分联系多寡和实际帮助。|Concise, distinguishes frequency of contact from practical support.
P162|19mNULP|未寄出的申请|Unsent application|想申请异地实习，家人要求按指定仪表生活才肯交住宿费。校内补助审批尚未有结果。|Hopes to intern elsewhere. Family conditions housing fees on conforming to prescribed appearance. A school grant decision is pending.|对将来有打算，分得清已落实的资源和口头承诺。|Forward-looking, separates secured resources from promises.
P163|24mSTH|街角修车铺|Corner bike shop|在镇上跟师傅修自行车，熟客习惯使用自选称呼。上次外出培训的住宿安排反而令人尴尬。|Repairs bicycles in a town where regulars use a chosen name. Lodging at a recent out-of-town training session was awkward.|幽默，愿意举小事说明熟悉与陌生环境的差别。|Wry, illustrates contrasts between familiar and unfamiliar settings.
P164|22aWUM|流动书箱|Travelling library|轮流在多个社区推广阅读，活动方对介绍用名的处理不一。会要求先看简介，常在往返的公交上用耳机听校对稿。|Promotes reading across neighbourhoods. Organisers differ in how names appear. Requests a preview and often listens to draft introductions through headphones on the bus.|好奇，会指出同一类场所内部的差别。|Curious, notes variation within a single category of venue.
P165|37wERMP|园里的苗圃|Village nursery|和家人合营苗圃，亲属常催婚。订单旺季无法轻易离开，但有单独的工作间可与友人通话。|Runs a plant nursery with relatives who press for marriage. Busy seasons restrict travel, though a separate workroom allows private calls.|擅长协调，回答家庭支持时会分开考虑生计和情感。|Diplomatic, considers livelihood and emotional support separately.
P166|20nCUH|轮椅坐席|Accessible seating|使用轮椅，室友一起实地查过几家场馆。最看重无障碍洗手间和能从入口到达的座位。|Uses a wheelchair and checks venues with a roommate. Accessible toilets and a clear route from entrance to seat matter most.|坚持核实细节，不会把有坡道等同于全程无障碍。|Exacting about access along the entire route, beyond an entrance ramp.
P167|23wAUL|快递转寄|Forwarded parcels|短期派遣工作频繁换住处，快递常被转寄。常用证件和日常称呼不同，取件时偶有追问。|Temporary postings require frequent moves. Forwarded parcels sometimes prompt questions about the difference between ID and everyday names.|耐心有限，愿意描述具体障碍，不爱重复说明身份。|Impatient with repetition, willing to describe specific barriers.
P168|42qNTM|剧场灯光|Theatre lights|为镇上剧场管灯光，搭档可以调班。听力下降后，与陌生人沟通更依赖文字。|Runs lighting at a theatre in town. A colleague can swap shifts. Hearing loss makes written exchanges with strangers important.|沉着，重视书面渠道能否得到及时回应。|Composed, attentive to response times on written channels.
P169|21nEUM|跨区就诊|Across town|刚转专业，常在两校区之间坐校车，午间能在系里自习。另有固定就诊习惯，宁可路远也去按自选称呼叫号的服务点。|Changed majors and rides a shuttle between two campuses. Studies in the department at noon. For health visits, travels farther to a clinic that uses a chosen name.|愿意权衡，对距离、费用和尊重有不同评价。|Weighs distance, cost and respectful treatment separately.
P170|18nWULP|共用的平板|Shared tablet|在家备考，家人定期查阅共用设备上的聊天记录。能在图书室短暂独处。|Prepares for exams at home. Relatives regularly check messages on a shared device. A reading room offers brief privacy.|惜字如金，常把复习拆成小段，记住进度后再换地方。|Economical with words, studies in short spells and remembers where to resume after moving.
P171|23mCULI|重新选课|Back to class|少年时曾因性别表达被强制送入所谓“矫正”机构，通信受到控制。现在重返课堂，对统一收表和强制署名很警觉。|As a teenager, was confined in a so-called correction facility over gender expression. Outside contact was restricted. Now back in class, wary of mandatory names and group collection of forms.|重视退出权，建立信任需要时间，愿意谈有选择权的安排。|Values withdrawal rights. Trust takes time, and options for retaining control matter.
P172|31qSUM|合唱谱架|Choir stand|周末合唱时能自选舒适声部。平日在开放工位接热线，久谈容易疲劳。下班回家后常独自听排练录音。|Chooses a comfortable vocal part in a weekend choir. Long hotline shifts in an open office tire the voice. Often listens to rehearsal recordings alone at home.|善于倾听，在排练中喜欢琢磨不同声部怎样配合。|A good listener, curious about how the different parts fit together in rehearsal.
P173|20mETH|送餐地图|Delivery map|在镇上送餐，商户愿意留地方休息，同伴建了互助群。下雨天失去的收入难补回来。|Delivers meals in town. Vendors offer rest stops and peers share help through a chat group. Earnings lost to rain are hard to replace.|反应快，想到收入时会区分日常水平和突发损失。|Quick-thinking, distinguishes usual earnings from unexpected losses.
P174|24wNUMP|返乡车票|Ticket home|在外地准备资格考试，父母把节日团聚和改变穿着挂钩。与堂亲仍保持亲密联系。|Prepares for a licensing exam away from home. Parents make holiday visits conditional on clothing changes. A cousin stays close.|重感情，遇到笼统的家庭问题会先想指的是哪些人。|Sentimental, considers which relatives a broad family question includes.
P175|19wXRM|山间信号|Patchy reception|住处上网不稳定，偶尔步行至邻村下载课件。珍惜线上的同伴交流，但经常错过直播。|Unreliable internet sometimes means walking to another village for course downloads. Online peers are valued, though live sessions are often missed.|有耐性，能分清没有参与和没有参与机会。|Patient, distinguishes nonattendance from lack of opportunity.
P176|56nAUH|旧厂俱乐部|Factory club|从工厂退休后组织棋牌小组，长期伴侣能陪诊。遇到只谈升学和求职的问卷常找不到对应项。|Organises a games club after retiring from factory work. A long-term partner accompanies appointments. School and job seeking categories rarely fit.|爽快，喜欢用日常例子说明不适用之处。|Forthright, uses everyday examples to explain inapplicable questions.
P177|21wEULP|奖学金续期|Scholarship renewal|靠奖学金和助教费生活，家里威胁若继续按自己意愿生活便停止资助。期末前难安排额外开销。|Lives on a scholarship and teaching stipend. Family threatens to withdraw support over personal expression. Extra expenses are hard before term ends.|务实，会仔细核算能否持续负担。|Practical, considers whether a cost is sustainable.
P178|29nWTM|街市账本|Market ledger|和伴侣在小镇摆摊，用共用账本记录日常开支。进货常用现金，月收入波动很大。|Runs a market stall with a partner and shares a household ledger. Cash purchases and uneven income complicate monthly estimates.|认真记账，宁愿说明范围也不随便报出精确数字。|Meticulous, prefers a range when exact amounts are uncertain.
P179|22wSUH|新生向导|Campus guide|给新生做校园向导，几位老师愿意纠正点名册。公开活动之外也需要自己的休息时间。|Guides new students on campus. Several teachers will correct attendance lists. Public events leave a need for private downtime.|热心但有边界，区分愿意帮忙和能投入的精力。|Generous with clear boundaries between willingness and available energy.
P180|18fCUM|拳馆课表|Boxing classes|刚开始独自在外生活，在拳馆上体能课。教练尊重个人界限，但公共更衣区缺少隔间。|Recently moved out and started fitness classes at a boxing gym. The coach respects boundaries, but changing areas lack private stalls.|直率，能分别描述工作人员和设施。|Direct, describes staff conduct and facilities separately.
P181|19nARMP|冬日长途车|Winter bus|冬天乡村客车班次减少，亲戚以不再接送为由要求停止和线上同伴来往。偶尔有邻居顺路帮忙。|Winter buses run less often. Relatives threaten to stop giving rides over online friendships. A neighbour sometimes helps.|沉默寡言，关注替代交通是否可靠。|Quiet, checks whether alternative transport is dependable.
P182|22mEUM|面试通知|Interview notices|面试时习惯先问清资料如何流转。上次招聘中，一份旧姓名的证明被转发到多人邮箱。|Asks how paperwork circulates after a certificate with an earlier name was emailed to several people during recruitment.|严谨，分得清不安、实际披露和后续影响。|Precise, separates concern, actual disclosure and its consequences.
P183|41fSUH|班级家长会|Parent meetings|与伴侣分担孩子的学校事务，班主任愿意私下沟通。家庭关系表格的固定栏位有时难填。|Shares school duties with a partner. The teacher welcomes private communication. Fixed categories for family relationships can be hard to complete.|耐心解释，希望能按自己的说法描述家庭角色。|Patient, prefers describing family roles in personal terms.
P184|20qXTL|周转宿舍|Temporary quarters|在镇上学烘焙，住多人的周转宿舍。手机可以上网，很少有不被打扰的时间。|Studies baking in town and shares temporary quarters with several trainees. Internet is available but interruptions are frequent.|有点急躁，开工前总会估计能有多久不被打断。|Restless, gauges the likely stretch of uninterrupted time before starting a task.
P185|23nWUM|一张借书证|Library card|在书店排班。常去的图书馆能设置阅读昵称，取预约书仍用登记姓名。查目录用馆内终端，写读书笔记则用私人手机。|Works shifts at a bookshop. The library allows an alias but uses the registered name for pickups. Searches the catalogue on library terminals and writes reading notes on a personal phone.|善于找例外，回答前会回想上次实际使用。|Alert to exceptions, thinks back to the last actual visit.
P186|38wCRM|山路巡检|Hill routes|在村里巡检供水管道，工作地点常变。和两位同事互相代班，夜间无法随时找人帮忙。|Inspects rural water lines along changing routes. Two colleagues cover shifts, but help is rarely available at night.|讲求证据，会区分白天和夜间的可及性。|Evidence-minded, considers daytime and overnight access separately.
P187|24nNULP|库存盘点|Stocktake|和亲属在同一家公司上班，家人曾以岗位调整为由要求在工作场合隐藏身份。正在寻找新机会。|Works at a company with relatives. Family invoked reassignment to demand concealment at work. Now exploring other jobs.|内敛，区分主动保留隐私和被要求隐瞒。|Reflective, distinguishes privacy by choice from compelled concealment.
P188|27wETH|夜校板书|Evening classes|在镇上教成人书法，学生逐渐习惯自选称呼。白天照顾生病的朋友，下课后能独自备课，仍需随时接听朋友的来电。|Teaches evening calligraphy in town. Learners have grown used to a chosen name. Cares for an ill friend by day. Prepares lessons alone after class, remaining on call for the friend.|条理清楚，会注意题目限定的是最近一周还是平常。|Organised, attentive to whether an item asks about a recent week or ordinary life.
P189|21qSUM|电台小样|Radio demo|做播客剪辑，和朋友约好发布前先听成片。曾被听众按声音揣测身份，仍享受声音创作。|Edits podcasts and agrees on final playback with friends. Listeners have guessed at identity from voice. Audio work remains enjoyable.|有想象力，乐于解释感受如何并存。|Imaginative, happy to explain how different feelings coexist.
P190|18wEULP|被取消的社团课|Cancelled club|父母看见学校社团宣传后要求退出，还会查看课表。和同学偶尔在食堂聊几分钟。|Parents demanded withdrawal after seeing a club notice and now check the timetable. Brief conversations with classmates happen at lunch.|谨慎观察，难以用参加活动的次数衡量友谊。|Watchful, finds attendance counts a poor account of friendship.
P191|24wCTM|裁剪样衣|Sample garments|在镇上做样衣，认识愿意修改版型的师傅。购买现成衣服方便得多，但尺码表经常不合用。|Makes sample garments in town and knows a tailor who adapts patterns. Ready-made clothes are convenient but sizing charts rarely fit.|心细，关心选项是否能表达实际身体舒适度。|Detail-oriented, considers how options capture physical comfort.
P192|19mWUL|借宿日历|Between rooms|租约临时中止，在不同朋友家短住。能找到地方过夜，却无法提供长期通信地址。|An abruptly ended lease led to short stays with different friends. Overnight shelter is available without a stable mailing address.|习惯安排后路，会按下次得搬家的日子估算压力。|Always has a backup plan, gauges pressure by the date of the next move.
P193|33wNUH|婚礼座位表|Wedding seating|和朋友合办婚礼策划工作室，团队会与客人核对称呼。忙季连续出差，很难维持固定社交。|Co-runs a wedding studio where the team checks preferred names with guests. Peak-season travel disrupts regular social plans.|善于社交，能辨别独处是自愿还是受工作所限。|Sociable, distinguishes chosen solitude from scheduling constraints.
P194|20mXRM|借用的地址|Borrowed address|住在村里，借用亲戚在镇上的地址收取网购物品。亲戚能帮收件，但没法帮着垫付费用。|Lives in a village and collects orders through a relative in town. The relative can receive parcels but cannot advance payment.|不愿欠人情，衡量求助时会考虑互惠压力。|Reluctant to impose, considers the pressure to reciprocate.
P195|23wEUMP|合同到期前|Before renewal|租房合同快到期，父母不断要求搬回去并停止使用自选称呼。朋友愿意一起看房。|A lease is ending and parents repeatedly demand a return home and abandonment of a chosen name. Friends offer to view flats together.|善于比较，会区分眼前变化与过去一年的整体状况。|Analytical, separates immediate changes from the wider past year.
P196|62wSRH|晒场电影|Village cinema|在村里帮忙放露天电影，邻居相识多年。愿意与熟人讨论养老，线上服务需要大字版。|Helps screen outdoor films among long-standing neighbours. Comfortable discussing ageing with familiar people. Online services need large print.|风趣，偏好短问题，愿意说清不同人生阶段。|Good-humoured, prefers short questions and can describe different life stages.
P197|21wAUM|异地的饭桌|Distant dinners|因轮岗搬到陌生城市，每周和老友视频吃饭。生病时临时买菜送药还得另找人。|Moved for a job rotation and shares weekly video dinners with old friends. Errands during illness require someone nearby.|念旧，会将情感陪伴和线下协助分开看待。|Nostalgic, distinguishes companionship from in-person help.
P198|26mWTLP|亲属代办|Family paperwork|在镇上做家具安装，亲属坚持代办证件并保管原件。遇到要当场核验身份的手续时容易耽搁。|Installs furniture in town. Relatives insist on processing and holding original documents, causing delays at in-person checks.|坦率，回答证件问题时会区分登记在名下和能自己取用。|Candid, distinguishes having a document from controlling access to it.
P199|22wCUH|无声排练|Silent rehearsal|在社区学手语，排练伙伴愿意改用文字讨论。报名系统只能通过语音回拨确认，时常得请人协助。|Studies sign language in a community group that discusses rehearsals by text. Voice-only booking callbacks often require help.|喜欢合作，关注需要别人代劳时还能保留多少隐私。|Collaborative, considers how much privacy remains when help is needed.
P200|18wSUM|新开的账户|First account|第一次单独开设银行账户，等候区叫号用号码，窗口仍要核对证件。正在学习自己安排日常开支。|Opened a first bank account independently. Queues use numbers, while the counter checks ID. Learning to budget daily expenses.|好学，对没有亲历的服务会明确说还没用过。|Eager to learn, clear about services yet to be tried.
""".splitlines()


# Four life circumstances are authored independently of the sampling margins.
_FAMILY = {
    'H': ('家人支持', 'Affirming family'),
    'M': ('家人意见不一或有条件支持', 'Mixed or conditional acceptance'),
    'L': ('家人不支持', 'Non-accepting family'),
    'U': ('家人态度未明', 'Family response unknown'),
}
_MONEY = {
    'I': ('经济独立', 'Financially independent'),
    'P': ('部分依赖他人', 'Partly reliant on others'),
    'D': ('主要依赖他人', 'Mainly reliant on others'),
}
_RELATIONSHIP = {
    'S': ('未婚单身', 'Never married, single'),
    'R': ('未婚恋爱中', 'Unmarried, in a relationship'),
    'C': ('未婚同居', 'Unmarried, living with a partner'),
    'M': ('已婚', 'Married'),
    'D': ('离异单身', 'Divorced, single'),
    'E': ('离异恋爱中', 'Divorced, in a relationship'),
    'W': ('丧偶单身', 'Widowed, single'),
}
_EDUCATION = {
    '初中毕业': 'Completed junior secondary school',
    '高中毕业': 'Completed senior secondary school',
    '高中复读': 'Repeating the final year of high school',
    '高中肄业': 'Left high school before graduation',
    '中职毕业': 'Secondary vocational qualification',
    '中职在读': 'Secondary vocational student',
    '大专在读': 'Junior college student',
    '大专休学': 'On leave from junior college',
    '大专毕业': 'Junior college diploma',
    '本科在读': 'Undergraduate student',
    '本科休学': 'On leave from undergraduate study',
    '本科毕业': 'Bachelor’s degree',
    '硕士在读': 'Master’s student',
    '硕士毕业': 'Master’s degree',
    '博士在读': 'Doctoral student',
}


def profiles(lang="en"):
    """The two display names refer to a single fictional person with a stable ID."""
    zh = str(lang).lower().startswith("zh")
    l = 1 if zh else 2
    j = l - 1
    panel = []
    for row in _CARDS:
        key, data, *pairs = row.split("|")
        identity = _IDENTITIES[data[2]]
        region, setting, support = _REGIONS[data[3]], _SETTINGS[data[4]], _SUPPORT[data[5]]
        title = pairs[j]
        bio = BIOGRAPHIES[key]
        fam, money, study, partner = bio[8:12]
        panel.append({
            "id": key, "age": int(data[:2]), "identity": identity[l], "group": identity[0],
            "region": region[0], "setting": setting[0], "support": support[0],
            "experience": _EXPERIENCES[data[6:]], "label": bio[j], "title": title,
            "family": _FAMILY[fam][j], "finances": _MONEY[money][j],
            "education": study if zh else _EDUCATION[study], "relationship": _RELATIONSHIP[partner][j],
            "background": bio[2+j], "context": bio[4+j], "voice": bio[6+j],
            "familyStory": bio[12+j], "choice": bio[14+j],
            "routine": ROUTINES[key][j], "partnered": partner in ("R","C","M","E"),
        })
    return panel


_FACTS = ('id','age','identity','region','setting','support','experience',
          'family','finances','education','relationship','partnered','routine')


def model_profile(row, lang, compact=False):
    """Keep facts and a personal trade-off with the same ID, including during retries."""
    facts = {k:row[k] for k in _FACTS}
    if facts['experience'] == 'none':
        facts['experience'] = 'unspecified'
    facts['name'] = row['label']
    facts['choice'] = row['choice']
    # Keep present routines and current plans even under tight budgets. Old
    # abbreviated sketches can describe a different stage of the same life.
    if not compact:
        for k in ('background','context','voice','familyStory'):
            facts[k] = row[k]
    return facts
