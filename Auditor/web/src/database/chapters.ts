export const units = [
  {
    "name": "데이터베이스 기본 구조와 데이터 독립성",
    "part": "기초",
    "refs": "67",
    "questions": [
      {
        "q": "인덱스 추가가 개념 스키마를 변경하지 않는 성질은?",
        "options": [
          {
            "text": "참조 무결성",
            "why": "외래키 참조의 유효성이다.",
            "correct": false
          },
          {
            "text": "물리적 독립성",
            "why": "내부 구조 변경으로부터 논리 구조를 보호한다.",
            "correct": true
          },
          {
            "text": "논리적 독립성",
            "why": "개념 구조와 외부 구조 사이의 독립성이다.",
            "correct": false
          },
          {
            "text": "원자성",
            "why": "트랜잭션 전부 또는 전무의 성질이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "전체 데이터베이스의 논리적 구조를 정의하는 것은?",
        "options": [
          {
            "text": "내부 스키마",
            "why": "저장 배치와 접근 경로이다.",
            "correct": false
          },
          {
            "text": "로그 파일",
            "why": "복구에 쓰는 변경 기록이다.",
            "correct": false
          },
          {
            "text": "외부 스키마",
            "why": "사용자 관점의 부분 구조이다.",
            "correct": false
          },
          {
            "text": "개념 스키마",
            "why": "전체 엔터티 및 관계를 표현한다.",
            "correct": true
          }
        ]
      },
      {
        "q": "표준 메타데이터 조회 스키마는?",
        "options": [
          {
            "text": "SYSTEM_LOG",
            "why": "표준 메타데이터 스키마 명칭이 아니다.",
            "correct": false
          },
          {
            "text": "ROLLBACK",
            "why": "트랜잭션 취소 명령이다.",
            "correct": false
          },
          {
            "text": "INFORMATION_SCHEMA",
            "why": "SQL 표준의 메타데이터 뷰를 제공한다.",
            "correct": true
          },
          {
            "text": "SAVEPOINT",
            "why": "부분 롤백 지점이다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "DBMS는 데이터의 정의·조작·제어를 제공하고 응용 프로그램과 물리 저장 구조를 분리한다. ANSI/SPARC 3단계 스키마는 외부(사용자별 뷰), 개념(전체 논리 구조), 내부(물리 저장)로 구성된다. 논리적 독립성은 개념 스키마 변경이 외부 스키마에 미치는 영향을 줄이고, 물리적 독립성은 내부 스키마 변경이 개념 스키마에 미치는 영향을 줄인다. 시스템 카탈로그에는 테이블·컬럼·제약조건·통계·권한 등 메타데이터가 저장되며 옵티마이저는 통계를 활용한다.",
    "example": "예: 인덱스를 추가해도 기존 SELECT의 의미는 바뀌지 않는다. 물리적 독립성의 예이다. 컬럼을 분리한 후 기존 뷰를 유지하는 것은 논리적 독립성을 확보하는 설계 사례이다.",
    "audit": "감리: 데이터 사전과 실제 DDL의 일치, 스키마 변경 이력, 통계 갱신 정책 및 영향도 분석 증적을 확인한다.",
    "table": [
      [
        "외부 스키마",
        "사용자별 관점"
      ],
      [
        "개념 스키마",
        "전체 논리적 구조"
      ],
      [
        "내부 스키마",
        "파일·페이지·인덱스 등 물리적 표현"
      ],
      [
        "INFORMATION_SCHEMA",
        "SQL 표준 메타데이터 조회 스키마"
      ]
    ]
  },
  {
    "name": "관계 모델, 키와 무결성",
    "part": "기초",
    "refs": "52,53",
    "questions": [
      {
        "q": "후보키의 필수 속성은?",
        "options": [
          {
            "text": "유일성만",
            "why": "슈퍼키는 최소성이 없을 수 있다.",
            "correct": false
          },
          {
            "text": "최소성만",
            "why": "유일하게 식별해야 한다.",
            "correct": false
          },
          {
            "text": "유일성과 최소성",
            "why": "어떤 속성을 제거해도 유일성을 잃어야 한다.",
            "correct": true
          },
          {
            "text": "NULL 허용",
            "why": "키 식별의 조건이 아니다.",
            "correct": false
          }
        ]
      },
      {
        "q": "참조 중인 부모 행의 삭제를 즉시 거절하는 정책은?",
        "options": [
          {
            "text": "SET DEFAULT",
            "why": "자식 FK를 기본값으로 변경한다.",
            "correct": false
          },
          {
            "text": "SET NULL",
            "why": "자식 FK를 NULL로 변경한다.",
            "correct": false
          },
          {
            "text": "CASCADE",
            "why": "자식 행도 연쇄 삭제한다.",
            "correct": false
          },
          {
            "text": "RESTRICT",
            "why": "참조 무결성을 유지하기 위해 삭제를 제한한다.",
            "correct": true
          }
        ]
      },
      {
        "q": "속성 5개, 튜플 12개인 릴레이션은?",
        "options": [
          {
            "text": "차수 5, 카디날리티 12",
            "why": "열과 행을 각각 센다.",
            "correct": true
          },
          {
            "text": "차수 12, 카디날리티 5",
            "why": "행과 열을 바꾸었다.",
            "correct": false
          },
          {
            "text": "차수 5, 카디날리티 60",
            "why": "셀 수는 카디날리티가 아니다.",
            "correct": false
          },
          {
            "text": "차수 60, 카디날리티 12",
            "why": "셀 수는 차수가 아니다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "릴레이션은 튜플의 집합이며 순서가 없다. 차수(degree)는 속성 수, 카디널리티는 튜플 수이다. 슈퍼키는 유일성을 만족하고 후보키는 유일성과 최소성을 만족한다. 기본키는 후보키 중 선택하며 NULL을 허용하지 않는다. 외래키는 참조 대상의 후보키 또는 지원되는 유일키를 참조한다. 외래키의 NULL 허용 여부는 별도 제약에 따른다.",
    "example": "예: DEPT(10), EMP(1,10)에서 DEPT 10 삭제 시 RESTRICT는 거절, CASCADE는 EMP 1도 삭제한다. SET NULL은 외래키가 NULL 허용일 때 가능하다. NO ACTION과 RESTRICT의 검증 시점 차이는 DBMS별 지원을 확인한다.",
    "audit": "감리: 업무 식별자 유일성, 복합키 최소성, FK 누락, 고아 데이터 및 연쇄 삭제 범위를 검증한다.",
    "table": [
      [
        "개체 무결성",
        "기본키 유일·NOT NULL"
      ],
      [
        "참조 무결성",
        "외래키는 유효한 참조값 또는 허용된 NULL"
      ],
      [
        "도메인 무결성",
        "타입·범위·CHECK"
      ],
      [
        "RESTRICT",
        "참조 행이 있으면 삭제 거절"
      ],
      [
        "CASCADE",
        "연쇄 삭제 또는 갱신"
      ],
      [
        "SET NULL",
        "외래키를 NULL로 설정"
      ],
      [
        "SET DEFAULT",
        "기본값 설정 후 제약 검증"
      ]
    ]
  },
  {
    "name": "ER·EER 모델과 관계 스키마 매핑",
    "part": "설계",
    "refs": "54,75",
    "questions": [
      {
        "q": "부서 1:N 직원의 일반적인 변환은?",
        "options": [
          {
            "text": "부서에 직원 FK만 저장",
            "why": "여러 직원을 단일 FK로 표현할 수 없다.",
            "correct": false
          },
          {
            "text": "부서와 직원의 PK 제거",
            "why": "식별성을 잃는다.",
            "correct": false
          },
          {
            "text": "직원 테이블에 부서 FK",
            "why": "N쪽에 1쪽 키를 저장한다.",
            "correct": true
          },
          {
            "text": "관계는 항상 별도 테이블",
            "why": "1:N에서 필수는 아니다.",
            "correct": false
          }
        ]
      },
      {
        "q": "전체 참여와 분리 특수화의 의미는?",
        "options": [
          {
            "text": "모든 상위 개체가 정확히 하나의 하위 타입에 속한다",
            "why": "전체는 적어도 하나, 분리는 최대 하나이다.",
            "correct": true
          },
          {
            "text": "하위 타입에는 키가 없어야 한다",
            "why": "상위 키를 상속할 수 있다.",
            "correct": false
          },
          {
            "text": "아무 하위 타입에 없어도 된다",
            "why": "부분 참여이다.",
            "correct": false
          },
          {
            "text": "동시에 여러 타입 소속이 필수이다",
            "why": "분리와 모순이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "약한 개체의 일반적인 식별자는?",
        "options": [
          {
            "text": "소유자 키와 부분키",
            "why": "두 값의 조합으로 식별한다.",
            "correct": true
          },
          {
            "text": "부분키 단독",
            "why": "소유자 간 중복될 수 있다.",
            "correct": false
          },
          {
            "text": "관계 이름",
            "why": "개별 튜플 식별값이 아니다.",
            "correct": false
          },
          {
            "text": "소유자 키 단독",
            "why": "한 소유자의 여러 약한 개체를 구분하지 못한다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "ER 모델은 개체, 속성, 관계와 참여 제약을 나타낸다. 강한 개체는 자체 키로 식별하고 약한 개체는 소유 개체의 키와 부분키를 결합한다. 1:N 관계는 N쪽에 1쪽의 PK를 FK로 배치하며 M:N은 관계 테이블로 변환한다. 1:1은 전체 참여 측에 FK와 UNIQUE를 배치하는 방식이 일반적이다. EER의 특수화는 상위 타입을 하위 타입으로 세분화한다. 전체 참여와 부분 참여, 분리(d)와 중첩(o)은 서로 독립적인 제약이다.",
    "example": "예: 직원 → (정규직, 계약직)이 전체·분리라면 직원은 정확히 하나의 하위 타입이다. 부서 1:N 직원은 EMP(dept_id FK), 주문 M:N 상품은 ORDER_ITEM(order_id, product_id, qty)로 변환한다. 약한 주문항목의 PK는 주문번호와 항목순번이다.",
    "audit": "감리: 업무 카디널리티, 참여 필수 여부, 식별 관계, 관계 속성 누락, 상속 표현 및 물리 모델 추적성을 확인한다.",
    "table": [
      [
        "전체 참여",
        "모든 상위 개체가 하나 이상의 하위 타입에 속함"
      ],
      [
        "부분 참여",
        "어느 하위 타입에도 속하지 않을 수 있음"
      ],
      [
        "분리",
        "둘 이상의 하위 타입에 동시 소속 불가"
      ],
      [
        "중첩",
        "동시 소속 허용"
      ],
      [
        "약한 개체",
        "소유자 키+부분키"
      ]
    ]
  },
  {
    "name": "관계대수와 관계해석",
    "part": "설계",
    "refs": "64",
    "questions": [
      {
        "q": "모든 필수 과목을 이수한 학생 검색에 적합한 연산은?",
        "options": [
          {
            "text": "개명",
            "why": "이름 변경이다.",
            "correct": false
          },
          {
            "text": "카티션 곱",
            "why": "모든 쌍만 생성한다.",
            "correct": false
          },
          {
            "text": "투영",
            "why": "열 선택이다.",
            "correct": false
          },
          {
            "text": "나눗셈",
            "why": "모든 조건에 대응되는 튜플을 찾는다.",
            "correct": true
          }
        ]
      },
      {
        "q": "관계대수에서 행을 제한하는 연산은?",
        "options": [
          {
            "text": "투영 π",
            "why": "속성을 선택한다.",
            "correct": false
          },
          {
            "text": "개명 ρ",
            "why": "이름을 변경한다.",
            "correct": false
          },
          {
            "text": "선택 σ",
            "why": "조건에 맞는 튜플만 선택한다.",
            "correct": true
          },
          {
            "text": "합집합",
            "why": "두 집합을 결합한다.",
            "correct": false
          }
        ]
      },
      {
        "q": "선택 조건 A=3 AND F=9를 내부조인 전 분리하는 조건은?",
        "options": [
          {
            "text": "외부조인도 무조건 동일",
            "why": "NULL 확장 행이 달라질 수 있다.",
            "correct": false
          },
          {
            "text": "A와 F가 각각 해당 입력에서 평가 가능",
            "why": "독립 조건을 먼저 적용해도 의미가 같다.",
            "correct": true
          },
          {
            "text": "OR도 항상 같은 방식으로 분리",
            "why": "OR에서는 한 조건만 참인 행이 누락된다.",
            "correct": false
          },
          {
            "text": "투영은 모든 조인키 제거",
            "why": "조인에 필요한 키를 유지해야 한다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "관계대수는 연산 순서를 기술하는 절차적 질의 언어이다. 관계해석은 결과의 조건을 기술하는 선언적 방식이며 튜플 관계해석과 도메인 관계해석이 있다. 순수 관계대수는 집합 의미론을 따른다. 선택은 행을 거르고 투영은 열을 선택하며 중복을 제거한다. 합집합·교집합·차집합은 합집합 호환성이 필요하다. 나눗셈은 모든 조건을 만족하는 대상을 찾는다.",
    "example": "예: 수강(학생,과목)={(A,DB),(A,OS),(B,DB)}, 필수과목={DB,OS}. 수강÷필수과목={A}. 내부 조인에서 양쪽 입력에만 각각 걸리는 AND 조건은 조인 전에 선택을 적용할 수 있으나 OR 조건을 동일 방식으로 분해하면 결과가 달라진다.",
    "audit": "감리: 질의 재작성의 의미 보존, 외부 조인 NULL 처리 및 결과 건수 검증을 점검한다.",
    "table": [
      [
        "σ 선택",
        "행 조건"
      ],
      [
        "π 투영",
        "속성 선택"
      ],
      [
        "× 곱",
        "모든 튜플 쌍"
      ],
      [
        "⋈ 조인",
        "조건에 따라 결합"
      ],
      [
        "÷ 나눗셈",
        "모든 요구값과 관계된 대상"
      ],
      [
        "ρ 개명",
        "이름 변경"
      ]
    ]
  },
  {
    "name": "함수 종속과 정규화",
    "part": "설계",
    "refs": "56",
    "questions": [
      {
        "q": "R(A,B,C), FD A→B, B→C의 A+는?",
        "options": [
          {
            "text": "A",
            "why": "함수 종속을 적용하지 않았다.",
            "correct": false
          },
          {
            "text": "ABC",
            "why": "A에서 B, B에서 C를 얻는다.",
            "correct": true
          },
          {
            "text": "AB",
            "why": "이행성을 누락했다.",
            "correct": false
          },
          {
            "text": "AC",
            "why": "B를 누락했다.",
            "correct": false
          }
        ]
      },
      {
        "q": "BCNF의 조건은?",
        "options": [
          {
            "text": "모든 속성이 원자값",
            "why": "1NF에 해당한다.",
            "correct": false
          },
          {
            "text": "다치 종속만 제거",
            "why": "4NF의 핵심이다.",
            "correct": false
          },
          {
            "text": "모든 비자명 FD의 결정자가 슈퍼키",
            "why": "BCNF의 정확한 정의이다.",
            "correct": true
          },
          {
            "text": "모든 우변이 주요 속성",
            "why": "3NF의 예외 조건과 혼동했다.",
            "correct": false
          }
        ]
      },
      {
        "q": "중복된 부서명 중 한 행만 바꾸어 불일치가 생긴 것은?",
        "options": [
          {
            "text": "팬텀 읽기",
            "why": "동시 트랜잭션의 검색 집합 변화이다.",
            "correct": false
          },
          {
            "text": "갱신 이상",
            "why": "중복 사실 일부 변경에 따른 이상이다.",
            "correct": true
          },
          {
            "text": "삽입 이상",
            "why": "독립 사실의 등록 곤란이다.",
            "correct": false
          },
          {
            "text": "삭제 이상",
            "why": "삭제 시 다른 사실 소실이다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "함수 종속 X→Y는 X값이 같으면 Y값도 같음을 의미한다. 속성 폐포 X+는 X로 결정되는 속성 집합이다. 암스트롱 공리는 반사성, 증가성, 이행성이다. 1NF는 원자값, 2NF는 비주요 속성의 후보키에 대한 부분 종속 제거, 3NF는 모든 비자명한 X→A에서 X가 슈퍼키이거나 A가 주요 속성, BCNF는 모든 비자명 FD의 결정자가 슈퍼키이어야 한다. 4NF는 비자명 다치 종속의 결정자가 슈퍼키, 5NF는 비자명 조인 종속을 후보키로 설명할 수 있어야 한다.",
    "example": "예: R(학생,과목,교수,연구실), FD (학생,과목)→교수, 교수→연구실. 후보키는 (학생,과목). 부분 종속이 없지만 이행적 종속으로 3NF 위반. R1(학생,과목,교수), R2(교수,연구실)로 분해한다. 공통 속성 교수는 R2의 키이므로 이진 분해는 무손실이다. BCNF 분해는 종속성 보존을 잃을 수 있다.",
    "audit": "감리: 업무 규칙에서 FD 도출 근거, 정규화 결과, 키 및 조인 검증, 중복 데이터 갱신 절차를 확인한다.",
    "table": [
      [
        "삽입 이상",
        "독립 사실을 단독 등록하지 못함"
      ],
      [
        "삭제 이상",
        "행 삭제 시 다른 사실 상실"
      ],
      [
        "갱신 이상",
        "중복 사실의 일부만 변경"
      ],
      [
        "무손실 분해",
        "자연 조인으로 원래 관계 복원"
      ],
      [
        "종속성 보존",
        "분해 관계의 제약만으로 원래 FD 검증"
      ]
    ]
  },
  {
    "name": "반정규화와 물리 모델",
    "part": "설계",
    "refs": "63",
    "questions": [
      {
        "q": "큰 BLOB 컬럼을 별도 테이블로 분리하는 방법은?",
        "options": [
          {
            "text": "해시 조인",
            "why": "조인 알고리즘이다.",
            "correct": false
          },
          {
            "text": "테이블 병합",
            "why": "테이블을 통합한다.",
            "correct": false
          },
          {
            "text": "수평 분할",
            "why": "행 기준으로 나눈다.",
            "correct": false
          },
          {
            "text": "수직 분할",
            "why": "속성 기준으로 나눈다.",
            "correct": true
          }
        ]
      },
      {
        "q": "반정규화의 주된 위험은?",
        "options": [
          {
            "text": "모든 FK 자동 제거",
            "why": "필수적인 특성이 아니다.",
            "correct": false
          },
          {
            "text": "항상 조회 속도 저하",
            "why": "조회 성능 향상이 목표일 수 있다.",
            "correct": false
          },
          {
            "text": "모든 트랜잭션 제거",
            "why": "반정규화와 무관하다.",
            "correct": false
          },
          {
            "text": "중복 데이터 불일치",
            "why": "쓰기 시 여러 복제 사실을 일관되게 유지해야 한다.",
            "correct": true
          }
        ]
      },
      {
        "q": "반정규화 승인에 가장 적절한 근거는?",
        "options": [
          {
            "text": "테이블 수 최소화만",
            "why": "정합성과 성능을 보장하지 않는다.",
            "correct": false
          },
          {
            "text": "측정된 성능 병목과 정합성 유지 방안",
            "why": "효과와 위험을 함께 검증한다.",
            "correct": true
          },
          {
            "text": "개발자 선호",
            "why": "객관적 증적이 아니다.",
            "correct": false
          },
          {
            "text": "인덱스 전부 삭제",
            "why": "불필요하고 위험하다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "반정규화는 측정된 성능 요구에 따라 논리적 정규 구조에 중복 또는 물리적 재구성을 도입하는 설계 기법이다. 테이블 병합은 조인 비용을 낮추고, 수직 분할은 컬럼을 나누며, 수평 분할은 행을 나눈다. 중복 컬럼·요약 테이블은 읽기 성능을 높일 수 있으나 쓰기 일관성과 저장 비용을 추가한다. 단순 인덱스 추가나 파티셔닝은 반드시 논리적 반정규화를 의미하지 않는다.",
    "example": "예: 거래 테이블의 월별 합계를 별도 보관하면 조회는 빠르지만 거래 취소·정정 시 집계 갱신이 필요하다. 큰 첨부 BLOB을 별도 테이블로 옮기는 것은 수직 분할이다.",
    "audit": "감리: 반정규화 승인 근거, 전후 실행계획, 동시 갱신·복구 절차, 데이터 불일치 탐지 및 정합성 검증을 확인한다.",
    "table": [
      [
        "수평 분할",
        "행 기준"
      ],
      [
        "수직 분할",
        "열 기준, 재결합 키 유지"
      ],
      [
        "테이블 병합",
        "조인 비용 절감"
      ],
      [
        "파생 컬럼",
        "계산값 저장"
      ],
      [
        "요약 테이블",
        "집계 결과 사전 계산"
      ]
    ]
  },
  {
    "name": "SQL 기본·집계·NULL",
    "part": "SQL",
    "refs": "58",
    "questions": [
      {
        "q": "값 10,NULL,20에 대한 COUNT(v), AVG(v)는?",
        "options": [
          {
            "text": "3,10",
            "why": "NULL을 0으로 취급한 오류이다.",
            "correct": false
          },
          {
            "text": "3,15",
            "why": "COUNT(v)는 NULL을 제외한다.",
            "correct": false
          },
          {
            "text": "2,10",
            "why": "AVG 분모는 2이다.",
            "correct": false
          },
          {
            "text": "2,15",
            "why": "NULL을 제외한다.",
            "correct": true
          }
        ]
      },
      {
        "q": "그룹별 합계가 100 초과인 그룹을 거르는 절은?",
        "options": [
          {
            "text": "HAVING",
            "why": "집계 후 그룹을 필터링한다.",
            "correct": true
          },
          {
            "text": "WHERE",
            "why": "집계 전에 행을 필터링한다.",
            "correct": false
          },
          {
            "text": "FROM",
            "why": "입력 관계를 지정한다.",
            "correct": false
          },
          {
            "text": "ORDER BY",
            "why": "결과 정렬이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "NULL을 비교하는 올바른 조건은?",
        "options": [
          {
            "text": "col <> NULL",
            "why": "UNKNOWN이 된다.",
            "correct": false
          },
          {
            "text": "col = NULL",
            "why": "UNKNOWN이 된다.",
            "correct": false
          },
          {
            "text": "col IS NULL",
            "why": "NULL 검사를 위한 술어이다.",
            "correct": true
          },
          {
            "text": "col = 0",
            "why": "0은 NULL과 다르다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "SQL은 DDL(CREATE, ALTER, DROP), DML(SELECT, INSERT, UPDATE, DELETE; SELECT를 DQL로 따로 분류하기도 함), DCL(GRANT, REVOKE), TCL(COMMIT, ROLLBACK, SAVEPOINT)로 구분한다. TRUNCATE는 통상 DDL로 분류하며 트랜잭션 동작은 제품별로 다르다. 논리적 처리 순서는 FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → FETCH/LIMIT이다. NULL 비교는 3값 논리(TRUE, FALSE, UNKNOWN)를 적용한다.",
    "example": "예: 값 10, NULL, 30의 COUNT(*)=3, COUNT(v)=2, AVG(v)=20. WHERE v <> 10은 NULL을 선택하지 않는다. AVG(COALESCE(v,0))는 40/3이다.",
    "audit": "감리: NULL·기본값·빈 집합 처리, 집계 결과 검증, 권한 분리 및 트랜잭션 범위를 점검한다.",
    "table": [
      [
        "COUNT(*)",
        "모든 행"
      ],
      [
        "COUNT(col)",
        "NULL 제외"
      ],
      [
        "SUM/AVG",
        "NULL 제외"
      ],
      [
        "WHERE",
        "그룹 전 행 필터"
      ],
      [
        "HAVING",
        "그룹 후 필터"
      ],
      [
        "IS NULL",
        "NULL 확인"
      ]
    ]
  },
  {
    "name": "SQL 조인과 결과 계산",
    "part": "SQL",
    "refs": "53",
    "questions": [
      {
        "q": "위 예제에서 FULL OUTER JOIN의 행 수는?",
        "options": [
          {
            "text": "4",
            "why": "왼쪽 외부 조인의 결과이다.",
            "correct": false
          },
          {
            "text": "2",
            "why": "내부 조인의 결과이다.",
            "correct": false
          },
          {
            "text": "5",
            "why": "매칭 2+왼쪽 불일치 2+오른쪽 불일치 1이다.",
            "correct": true
          },
          {
            "text": "9",
            "why": "카티션 곱이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "LEFT JOIN 뒤 WHERE R.amt>0을 적용하면?",
        "options": [
          {
            "text": "오른쪽 불일치 NULL 행이 제거된다",
            "why": "UNKNOWN은 WHERE를 통과하지 못한다.",
            "correct": true
          },
          {
            "text": "NULL이 0으로 변환된다",
            "why": "자동 변환되지 않는다.",
            "correct": false
          },
          {
            "text": "CROSS JOIN으로 변한다",
            "why": "조인 조건이 사라지는 것이 아니다.",
            "correct": false
          },
          {
            "text": "왼쪽 모든 행이 반드시 유지된다",
            "why": "WHERE가 불일치 행을 제거한다.",
            "correct": false
          }
        ]
      },
      {
        "q": "같은 키의 L행 3개, R행 4개가 매칭될 때 INNER 결과는?",
        "options": [
          {
            "text": "3행",
            "why": "왼쪽 행만 세었다.",
            "correct": false
          },
          {
            "text": "4행",
            "why": "오른쪽 행만 세었다.",
            "correct": false
          },
          {
            "text": "7행",
            "why": "합이 아니라 곱이다.",
            "correct": false
          },
          {
            "text": "12행",
            "why": "모든 매칭 쌍 3×4이다.",
            "correct": true
          }
        ]
      }
    ],
    "theory": "INNER JOIN은 일치하는 쌍만, LEFT OUTER JOIN은 왼쪽의 불일치 행도 NULL 확장하여, FULL OUTER JOIN은 양쪽의 불일치 행을 모두 보존한다. CROSS JOIN은 모든 쌍을 생성한다. ON은 매칭 조건이고 WHERE는 조인 결과에 적용되므로 외부조인에서 위치에 따라 결과가 달라진다. USING과 NATURAL JOIN의 공통 컬럼 출력은 ON과 차이가 있을 수 있다.",
    "example": "예: L(id,name)=(1,A),(2,B),(3,C), R(id,amt)=(1,10),(1,20),(4,40). ON L.id=R.id 기준 INNER 2행, LEFT 4행, FULL 5행, CROSS 9행. SELECT *의 ON 조인은 4열, USING(id)은 공통키를 하나로 표현하므로 3열이다. MySQL 8에는 FULL OUTER JOIN 직접 문법이 없어 LEFT JOIN과 오른쪽 미매칭 UNION ALL 등으로 구현한다.",
    "audit": "감리: 1:N 조인에 의한 집계 중복, NULL 확장, 누락 행, 조인키 도메인 및 성능 검증을 확인한다.",
    "table": [
      [
        "INNER",
        "매칭 쌍"
      ],
      [
        "LEFT",
        "매칭+왼쪽 불일치"
      ],
      [
        "RIGHT",
        "매칭+오른쪽 불일치"
      ],
      [
        "FULL",
        "매칭+양쪽 불일치"
      ],
      [
        "CROSS",
        "m×n행"
      ],
      [
        "SELF",
        "같은 테이블의 별칭 조인"
      ]
    ]
  },
  {
    "name": "서브쿼리·집합 연산·윈도 함수",
    "part": "SQL",
    "refs": "55,57,59,61",
    "questions": [
      {
        "q": "R=[a,a,a,b], S=[a,a,c]의 EXCEPT ALL은?",
        "options": [
          {
            "text": "[a,a,b]",
            "why": "a를 한 번만 차감했다.",
            "correct": false
          },
          {
            "text": "[b]",
            "why": "중복 제거 EXCEPT의 결과이다.",
            "correct": false
          },
          {
            "text": "[a,a,a,b,c]",
            "why": "차집합이 아니다.",
            "correct": false
          },
          {
            "text": "[a,b]",
            "why": "a의 빈도는 3−2, b는 1이다.",
            "correct": true
          }
        ]
      },
      {
        "q": "빈 서브쿼리에 대해 5 > ALL(...)의 결과는?",
        "options": [
          {
            "text": "TRUE",
            "why": "반례가 없는 보편 조건이다.",
            "correct": true
          },
          {
            "text": "NULL",
            "why": "빈 집합과 NULL 행은 다르다.",
            "correct": false
          },
          {
            "text": "FALSE",
            "why": "ANY의 빈 집합 결과와 혼동했다.",
            "correct": false
          },
          {
            "text": "오류",
            "why": "유효한 집합 비교이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "100,100,90의 DENSE_RANK는?",
        "options": [
          {
            "text": "2,2,3",
            "why": "첫 순위는 1이다.",
            "correct": false
          },
          {
            "text": "1,2,3",
            "why": "ROW_NUMBER 결과이다.",
            "correct": false
          },
          {
            "text": "1,1,3",
            "why": "RANK 결과이다.",
            "correct": false
          },
          {
            "text": "1,1,2",
            "why": "동률 다음 순위를 건너뛰지 않는다.",
            "correct": true
          }
        ]
      }
    ],
    "theory": "EXISTS는 서브쿼리의 행 존재 여부, IN은 멤버십, ANY는 하나 이상, ALL은 모든 비교의 참 여부를 판정한다. 빈 집합에서는 ANY가 FALSE, ALL이 TRUE이다. NOT IN은 우변에 NULL이 있으면 비교 결과 UNKNOWN이 발생할 수 있으므로 NOT EXISTS와 무조건 동등하지 않다. SQL의 UNION/INTERSECT/EXCEPT 기본은 중복 제거, ALL은 다중집합 연산이다. ROW_NUMBER는 순번, RANK는 동률 후 순위 건너뜀, DENSE_RANK는 동률 후 연속 순위이다.",
    "example": "예: R=[a,a,b,c], S=[a,b,b]이면 EXCEPT ALL=[a,c]. 점수 100,100,90의 RANK는 1,1,3, DENSE_RANK는 1,1,2. 고객별 주문 유무: WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id=c.id).",
    "audit": "감리: 서브쿼리 NULL 테스트, 동률 정렬 기준, 중복 처리, 실행계획 및 결과 대사 증적을 확인한다.",
    "table": [
      [
        "EXCEPT ALL",
        "max(왼쪽 빈도−오른쪽 빈도,0)"
      ],
      [
        "INTERSECT ALL",
        "min(양쪽 빈도)"
      ],
      [
        "UNION ALL",
        "빈도 합"
      ],
      [
        "상관 서브쿼리",
        "외부 행을 참조"
      ],
      [
        "NOT EXISTS",
        "조건 만족 행이 없음"
      ],
      [
        "윈도 함수",
        "행을 유지하며 분석값 계산"
      ]
    ]
  },
  {
    "name": "JDBC·프로시저·트리거·뷰",
    "part": "SQL",
    "refs": "51,60,62",
    "questions": [
      {
        "q": "JDBC 처리 순서로 적절한 것은?",
        "options": [
          {
            "text": "SQL 실행→연결→Statement",
            "why": "실행 전 연결이 필요하다.",
            "correct": false
          },
          {
            "text": "연결 획득→Statement 생성→SQL 실행→결과 처리",
            "why": "Statement는 연결에서 생성한다.",
            "correct": true
          },
          {
            "text": "결과 처리→연결→실행",
            "why": "결과는 실행 후 얻는다.",
            "correct": false
          },
          {
            "text": "Statement→결과→연결",
            "why": "연결 없이 정상 순서를 수행할 수 없다.",
            "correct": false
          }
        ]
      },
      {
        "q": "행 단위 트리거에서 8행 중 WHEN 조건 만족 3행의 액션 횟수는?",
        "options": [
          {
            "text": "8회",
            "why": "조건 불충족 행을 포함했다.",
            "correct": false
          },
          {
            "text": "1회",
            "why": "문장 단위와 혼동했다.",
            "correct": false
          },
          {
            "text": "3회",
            "why": "조건에 맞는 행마다 실행한다.",
            "correct": true
          },
          {
            "text": "0회",
            "why": "조건 만족 행이 있다.",
            "correct": false
          }
        ]
      },
      {
        "q": "명시 호출과 이벤트 자동 실행의 대응은?",
        "options": [
          {
            "text": "프로시저와 트리거",
            "why": "각각 명시 호출, 이벤트에 반응한다.",
            "correct": true
          },
          {
            "text": "카탈로그와 로그",
            "why": "메타데이터와 변경 기록이다.",
            "correct": false
          },
          {
            "text": "뷰와 인덱스",
            "why": "해당 실행 객체가 아니다.",
            "correct": false
          },
          {
            "text": "트리거와 프로시저",
            "why": "역으로 연결했다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "JDBC는 연결 획득 → 드라이버 연결 → Statement/PreparedStatement 생성 → SQL 실행 → 결과 처리 → 자원 해제 순으로 이해한다. PreparedStatement는 값 바인딩을 제공하며 SQL 인젝션 방어에 유용하나 동적 식별자는 별도 허용목록 검증이 필요하다. 저장 프로시저는 명시 호출, 트리거는 지정된 이벤트에 반응한다. 행 단위 트리거는 해당 각 행, 문장 단위는 문장마다 실행된다. 일반 뷰는 질의 정의를 저장하고 물리화 뷰는 결과를 저장·갱신한다. 트리거와 프로시저의 트랜잭션 제어 지원은 DBMS에 따라 다르다.",
    "example": "예: 8행 UPDATE 중 급여 증가와 부서=10 조건이 참인 5행에 행 단위 트리거가 설정되면 실제 액션은 5회이다. JDBC에서 autoCommit=false로 두고 출금과 입금을 실행한 후 commit(), 오류 시 rollback() 한다.",
    "audit": "감리: 연결 반환, 자원 해제, 바인딩, 트리거 부작용·재귀, 트랜잭션 및 권한을 검증한다.",
    "table": [
      [
        "Connection",
        "세션·트랜잭션"
      ],
      [
        "PreparedStatement",
        "매개변수 바인딩"
      ],
      [
        "ResultSet",
        "조회 결과"
      ],
      [
        "BEFORE/AFTER",
        "트리거 실행 시점"
      ],
      [
        "OLD/NEW",
        "변경 전후 값"
      ],
      [
        "물리화 뷰",
        "결과 저장 및 갱신 정책"
      ]
    ]
  },
  {
    "name": "인덱스와 저장 구조",
    "part": "성능",
    "refs": "65",
    "questions": [
      {
        "q": "범위 검색에 일반적으로 적합한 구조는?",
        "options": [
          {
            "text": "WAL",
            "why": "복구 로그이다.",
            "correct": false
          },
          {
            "text": "트리거",
            "why": "이벤트 실행 객체이다.",
            "correct": false
          },
          {
            "text": "B+Tree",
            "why": "정렬된 리프를 순회할 수 있다.",
            "correct": true
          },
          {
            "text": "Hash",
            "why": "순서 기반 탐색에 부적합하다.",
            "correct": false
          }
        ]
      },
      {
        "q": "희소 인덱스의 전통적인 전제는?",
        "options": [
          {
            "text": "모든 레코드마다 엔트리",
            "why": "밀집 인덱스에 해당한다.",
            "correct": false
          },
          {
            "text": "탐색 키 순서로 정렬된 데이터 파일",
            "why": "인접 구간을 순차 탐색할 수 있다.",
            "correct": true
          },
          {
            "text": "모든 키 NULL",
            "why": "인덱스 성질이 아니다.",
            "correct": false
          },
          {
            "text": "데이터 파일 완전 무작위",
            "why": "정렬 전제가 없다.",
            "correct": false
          }
        ]
      },
      {
        "q": "복합 인덱스 (A,B)에서 가장 일반적으로 유리한 조건은?",
        "options": [
          {
            "text": "B>5만 항상 최적",
            "why": "선두 키가 없으면 일반적으로 불리하다.",
            "correct": false
          },
          {
            "text": "A에 임의 함수 적용 시 항상 최적",
            "why": "함수 기반 인덱스 등의 예외가 필요하다.",
            "correct": false
          },
          {
            "text": "A=10 AND B>5",
            "why": "선두 키와 범위 조건을 사용한다.",
            "correct": true
          },
          {
            "text": "아무 조건 없이 항상 최적",
            "why": "비용에 따라 전체 스캔이 더 유리하다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "인덱스는 탐색 키에서 레코드 위치로 접근하는 구조이다. 밀집 인덱스는 모든 탐색 키값(또는 레코드)에 엔트리가 있고 희소 인덱스는 일부 값만 가지며 일반적으로 데이터 파일의 키 순서 정렬이 전제된다. 전통적인 단일 정렬 파일 모델에서 정렬 순서 기반의 희소 인덱스는 제한된다. B+Tree는 데이터 포인터를 리프에 두고 리프 연결로 범위 검색에 유리하다. 해시는 등가 검색에 적합하고 순서 기반 범위 검색에는 부적합하다. 클러스터링의 실제 구현은 제품별 차이가 있다.",
    "example": "예: (dept_id, hire_date) 인덱스는 dept_id=10 AND hire_date>=날짜에 유리하다. hire_date 단독은 일반적 선두 컬럼 원칙상 불리하지만 옵티마이저의 skip scan 등 예외가 있다. 팬아웃 100, 리프 10000개라면 루트→중간→리프 3레벨로 접근 가능하다(완전 충전 가정).",
    "audit": "감리: 실행계획, 카디널리티·분포, 중복 인덱스, DML 비용, 인덱스 설계 근거 및 통계 최신성을 검증한다.",
    "table": [
      [
        "B+Tree",
        "등가·범위 검색"
      ],
      [
        "Hash",
        "등가 검색"
      ],
      [
        "Bitmap",
        "낮은 카디널리티 분석 질의에 유리할 수 있음"
      ],
      [
        "복합 인덱스",
        "선두 컬럼 순서 중요"
      ],
      [
        "커버링",
        "인덱스만으로 필요한 컬럼 충족"
      ],
      [
        "희소",
        "일부 키 엔트리"
      ]
    ]
  },
  {
    "name": "조인 알고리즘과 비용 계산",
    "part": "성능",
    "refs": "66",
    "questions": [
      {
        "q": "정렬된 두 입력을 순차 병합하는 알고리즘은?",
        "options": [
          {
            "text": "Hash Join",
            "why": "해시 버킷 탐색이다.",
            "correct": false
          },
          {
            "text": "Sort-Merge Join",
            "why": "키 순서에 따라 병합한다.",
            "correct": true
          },
          {
            "text": "Nested Loop Join",
            "why": "행 또는 블록 단위 반복 탐색이다.",
            "correct": false
          },
          {
            "text": "CROSS JOIN",
            "why": "논리적 모든 쌍 생성이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "외부 20페이지, 내부 100페이지, 외부용 버퍼 5페이지의 블록 NL 읽기 비용은?",
        "options": [
          {
            "text": "400",
            "why": "외부 읽기 20을 누락했다.",
            "correct": false
          },
          {
            "text": "2020",
            "why": "페이지 NL 비용이다.",
            "correct": false
          },
          {
            "text": "420",
            "why": "20+ceil(20/5)×100이다.",
            "correct": true
          },
          {
            "text": "120",
            "why": "한 번씩 읽는 경우이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "해시 조인의 메모리 부족 시 발생 가능한 것은?",
        "options": [
          {
            "text": "DDL 자동 실행",
            "why": "조인 과정과 무관하다.",
            "correct": false
          },
          {
            "text": "항상 데이터 유실",
            "why": "정상적인 외부 메모리 처리 기법이다.",
            "correct": false
          },
          {
            "text": "디스크 spill",
            "why": "해시 파티션을 디스크에 기록할 수 있다.",
            "correct": true
          },
          {
            "text": "반드시 인덱스 삭제",
            "why": "필요하지 않다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "Nested Loop Join(NL)은 외부 입력의 각 행마다 내부를 탐색한다. 인덱스 NL은 내부 키 인덱스가 있을 때 유리하다. Sort-Merge Join은 조인키 정렬 후 병합하며 이미 정렬되어 있으면 정렬 비용을 줄인다. Hash Join은 일반적인 등가 조인에서 작은 입력을 해시 테이블로 구성하고 큰 입력을 탐색한다. 메모리 부족 시 파티션 분할과 디스크 spill이 발생할 수 있다.",
    "example": "예: 외부 100페이지, 내부 500페이지, 버퍼 12페이지(외부용 B−2=10). 단순 페이지 NL 비용=100+100×500=50100 I/O. 블록 NL 비용=100+ceil(100/10)×500=5100 I/O. 결과 쓰기 비용 제외. 메모리 충분한 단일 패스 해시라면 읽기 비용은 600페이지 수준이다.",
    "audit": "감리: 추정·실제 행 수 비교, 데이터 편향, 조인 순서, 해시 spill 및 메모리 사용량을 확인한다.",
    "table": [
      [
        "NL",
        "작은 외부 입력·내부 인덱스"
      ],
      [
        "Sort-Merge",
        "정렬된 입력·대량 병합"
      ],
      [
        "Hash",
        "대량 등가 조인"
      ],
      [
        "Block NL",
        "외부 블록을 묶어 내부 반복 탐색"
      ],
      [
        "Build/Probe",
        "해시 생성/탐색"
      ]
    ]
  },
  {
    "name": "옵티마이저·실행계획·튜닝",
    "part": "성능",
    "refs": "67",
    "questions": [
      {
        "q": "100000행, NDV=50 균등 분포의 등가 예상 행은?",
        "options": [
          {
            "text": "50",
            "why": "NDV 자체이다.",
            "correct": false
          },
          {
            "text": "5000",
            "why": "나눗셈 오류이다.",
            "correct": false
          },
          {
            "text": "100000",
            "why": "전체 행이다.",
            "correct": false
          },
          {
            "text": "2000",
            "why": "100000/50이다.",
            "correct": true
          }
        ]
      },
      {
        "q": "파티션 프루닝의 의미는?",
        "options": [
          {
            "text": "트랜잭션 롤백",
            "why": "복구 동작이다.",
            "correct": false
          },
          {
            "text": "불필요 파티션 읽기 제외",
            "why": "조건과 파티션 키를 이용한다.",
            "correct": true
          },
          {
            "text": "테이블 데이터 삭제",
            "why": "논리 데이터 제거가 아니다.",
            "correct": false
          },
          {
            "text": "모든 파티션 병합",
            "why": "반대 개념이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "가장 적절한 튜닝 검증은?",
        "options": [
          {
            "text": "통계를 영구 고정",
            "why": "분포 변화에 대응하지 못한다.",
            "correct": false
          },
          {
            "text": "모든 SQL 힌트 강제",
            "why": "계획 유연성을 저해할 수 있다.",
            "correct": false
          },
          {
            "text": "대표 부하에서 실행계획과 실제 성능 비교",
            "why": "정합성과 개선 효과를 검증한다.",
            "correct": true
          },
          {
            "text": "인덱스 사용 여부만 확인",
            "why": "인덱스가 항상 효율적이지 않다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "비용 기반 옵티마이저는 통계, 선택도, 비용 모델로 접근 경로와 조인 순서를 결정한다. 선택도는 조건에 부합하는 행 비율로 정의할 수 있으며, 균등 분포 가정에서 등가 조건의 선택도는 1/NDV이다. SARGable 조건은 인덱스 검색 범위를 구성하기 쉬운 조건이다. 실행계획의 추정 행과 실제 행 차이는 통계 부정확, 컬럼 상관관계, 파라미터 편향에서 발생할 수 있다.",
    "example": "예: 100만 행, 부서값 100종 균등이면 dept=10 예상 10000행. DATE(ts)=특정일 대신 ts>=시작 AND ts<다음날의 범위 조건이 일반적으로 인덱스 활용에 유리하다. 전체 스캔도 대량 조회에서는 최적일 수 있다.",
    "audit": "감리: SLA, 대표 SQL, 실제 데이터 규모 및 편향, 실행계획 전후 비교, 운영 영향과 롤백 계획을 확인한다.",
    "table": [
      [
        "Full scan",
        "테이블 전범위 읽기"
      ],
      [
        "Index range scan",
        "키 구간 접근"
      ],
      [
        "히스토그램",
        "편향된 값 분포 반영"
      ],
      [
        "파티션 프루닝",
        "불필요 파티션 제외"
      ],
      [
        "EXPLAIN",
        "계획 확인"
      ],
      [
        "실행 기반 분석",
        "실제 행·시간 확인, 실행 부작용 주의"
      ]
    ]
  },
  {
    "name": "트랜잭션 ACID·스케줄·직렬가능성",
    "part": "트랜잭션",
    "refs": "68",
    "questions": [
      {
        "q": "동일 항목에서 충돌하지 않는 쌍은?",
        "options": [
          {
            "text": "W1(X),W2(X)",
            "why": "두 쓰기가 충돌한다.",
            "correct": false
          },
          {
            "text": "R1(X),W2(X)",
            "why": "쓰기 포함 충돌이다.",
            "correct": false
          },
          {
            "text": "W1(X),R2(X)",
            "why": "쓰기 포함 충돌이다.",
            "correct": false
          },
          {
            "text": "R1(X),R2(X)",
            "why": "둘 다 읽기이다.",
            "correct": true
          }
        ]
      },
      {
        "q": "선행 그래프 T1→T2→T1의 판정은?",
        "options": [
          {
            "text": "충돌 직렬가능하지 않다",
            "why": "사이클이 존재한다.",
            "correct": true
          },
          {
            "text": "충돌 없음",
            "why": "간선 자체가 충돌을 나타낸다.",
            "correct": false
          },
          {
            "text": "항상 직렬가능하다",
            "why": "DAG 조건 위반이다.",
            "correct": false
          },
          {
            "text": "항상 엄격 스케줄이다",
            "why": "그래프만으로 엄격성을 보장할 수 없다.",
            "correct": false
          }
        ]
      },
      {
        "q": "w1(X),r2(X),c1,c2의 분류는?",
        "options": [
          {
            "text": "엄격 스케줄",
            "why": "미커밋 쓰기를 읽었다.",
            "correct": false
          },
          {
            "text": "회복 가능하지만 비연쇄는 아니다",
            "why": "T2는 T1 커밋 전에 읽지만 후에 커밋한다.",
            "correct": true
          },
          {
            "text": "비회복 가능",
            "why": "커밋 순서는 올바르다.",
            "correct": false
          },
          {
            "text": "직렬 스케줄",
            "why": "두 트랜잭션이 인터리빙된다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "ACID는 원자성, 일관성, 격리성, 지속성이다. 스케줄은 여러 트랜잭션 연산의 인터리빙이다. 동일 데이터에 대한 서로 다른 트랜잭션 연산 중 적어도 하나가 쓰기이면 충돌이다. 충돌 직렬가능성은 선행 그래프가 DAG인지 확인한다. 읽기-읽기는 충돌하지 않는다. 회복 가능 스케줄은 읽은 값의 작성자가 먼저 커밋하고, 비연쇄 스케줄은 커밋된 값만 읽으며, 엄격 스케줄은 미커밋 쓰기 값을 읽거나 덮어쓰지 않는다.",
    "example": "예: r1(X),w2(X),r2(Y),w1(Y)는 X에서 T1→T2, Y에서 T2→T1이므로 사이클이다. 반면 w1(X),r2(X),c1,c2는 회복 가능하지만 비연쇄는 아니다. c는 commit이다.",
    "audit": "감리: 계좌이체 등 다중 갱신의 원자성, 실패 주입, 격리수준 설정, 경합과 데이터 불일치 사례를 검증한다.",
    "table": [
      [
        "R-R",
        "충돌 없음"
      ],
      [
        "R-W",
        "충돌, 읽은 값 변화 가능"
      ],
      [
        "W-R",
        "충돌, 미커밋 값 읽으면 dirty read"
      ],
      [
        "W-W",
        "충돌, 미커밋 덮어쓰기 위험"
      ],
      [
        "DAG",
        "충돌 직렬가능"
      ],
      [
        "사이클",
        "충돌 직렬가능 아님"
      ]
    ]
  },
  {
    "name": "동시성 제어·격리수준·MVCC",
    "part": "트랜잭션",
    "refs": "68,69",
    "questions": [
      {
        "q": "미커밋 쓰기를 읽는 충돌 유형은?",
        "options": [
          {
            "text": "Write-Write",
            "why": "덮어쓰기 위험이지 읽기는 아니다.",
            "correct": false
          },
          {
            "text": "Read-Read",
            "why": "두 읽기는 충돌하지 않는다.",
            "correct": false
          },
          {
            "text": "Write-Read",
            "why": "다른 트랜잭션의 미커밋 값을 읽는다.",
            "correct": true
          },
          {
            "text": "Read-Write",
            "why": "선행 읽기 이후 쓰기이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "같은 WHERE 조건으로 재조회 시 신규 행이 나타나는 현상은?",
        "options": [
          {
            "text": "Dirty read",
            "why": "미커밋 값을 읽는 현상이다.",
            "correct": false
          },
          {
            "text": "Phantom read",
            "why": "조건을 만족하는 행 집합이 변화한다.",
            "correct": true
          },
          {
            "text": "Lost update",
            "why": "갱신 손실이다.",
            "correct": false
          },
          {
            "text": "Deadlock",
            "why": "상호 자원 대기이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "MVCC에 대한 올바른 설명은?",
        "options": [
          {
            "text": "모든 동시성 이상 자동 제거",
            "why": "격리수준과 구현에 따라 다르다.",
            "correct": false
          },
          {
            "text": "항상 잠금 미사용",
            "why": "쓰기 잠금 등이 존재할 수 있다.",
            "correct": false
          },
          {
            "text": "버전 기반 읽기로 경합을 줄일 수 있다",
            "why": "스냅샷에 맞는 버전을 읽는다.",
            "correct": true
          },
          {
            "text": "로그 불필요",
            "why": "복구와 별개이다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "Dirty read는 미커밋 값을 읽는 현상, non-repeatable read는 동일 행을 반복 조회할 때 값이 달라지는 현상, phantom은 조건 검색 결과의 행 집합이 달라지는 현상이다. Lost update는 한 갱신이 다른 갱신을 덮어쓰는 문제이다. 표준 격리수준의 금지 현상과 실제 DBMS 구현은 다를 수 있다. MVCC는 여러 버전과 스냅샷을 활용하며 읽기-쓰기 경합을 줄이나 모든 이상을 자동 방지하지 않는다. Snapshot isolation은 write skew를 허용할 수 있다.",
    "example": "예: T1이 잔액 100→50을 미커밋 상태로 기록하고 T2가 50을 읽은 뒤 T1이 롤백하면 dirty read이다. T1이 잔액 100을 읽은 후 T2가 80으로 커밋하고 T1이 다시 80을 읽으면 non-repeatable read이다. MySQL InnoDB와 PostgreSQL은 표준 격리수준 명칭이 같아도 세부 동작이 다를 수 있다.",
    "audit": "감리: 업무별 격리수준, 동시 요청 재현, 재시도·낙관적 버전 검증, 잔액·재고 불변식을 점검한다.",
    "table": [
      [
        "READ UNCOMMITTED",
        "dirty/nonrepeatable/phantom 허용 가능"
      ],
      [
        "READ COMMITTED",
        "dirty 방지"
      ],
      [
        "REPEATABLE READ",
        "dirty·nonrepeatable 방지, 표준상 phantom 가능"
      ],
      [
        "SERIALIZABLE",
        "직렬 실행과 동등한 결과"
      ],
      [
        "MVCC",
        "버전 기반 읽기"
      ]
    ]
  },
  {
    "name": "로킹·교착상태·타임스탬프",
    "part": "트랜잭션",
    "refs": "69",
    "questions": [
      {
        "q": "기본 2PL이 보장하는 것은?",
        "options": [
          {
            "text": "충돌 직렬가능성",
            "why": "확장·수축 규칙으로 보장한다.",
            "correct": true
          },
          {
            "text": "모든 락 종료 시 해제",
            "why": "rigorous 2PL에 해당한다.",
            "correct": false
          },
          {
            "text": "모든 읽기 무잠금",
            "why": "2PL의 정의가 아니다.",
            "correct": false
          },
          {
            "text": "교착상태 절대 없음",
            "why": "기본 2PL은 교착 가능하다.",
            "correct": false
          }
        ]
      },
      {
        "q": "Lock point는?",
        "options": [
          {
            "text": "마지막 락 획득 시점",
            "why": "확장 단계가 끝나는 지점이다.",
            "correct": true
          },
          {
            "text": "항상 commit 시점",
            "why": "기본 2PL에서는 다를 수 있다.",
            "correct": false
          },
          {
            "text": "마지막 락 해제 시점",
            "why": "수축 단계 끝이다.",
            "correct": false
          },
          {
            "text": "첫 SQL 실행 시점",
            "why": "락 획득과 다르다.",
            "correct": false
          }
        ]
      },
      {
        "q": "Wait-die에서 젊은 트랜잭션이 오래된 보유자의 락을 요청하면?",
        "options": [
          {
            "text": "두 요청 모두 성공한다",
            "why": "배타락 충돌은 허용하지 않는다.",
            "correct": false
          },
          {
            "text": "오래된 보유자를 중단한다",
            "why": "wound-wait의 오래된 요청 상황과 혼동했다.",
            "correct": false
          },
          {
            "text": "젊은 요청자가 중단한다",
            "why": "젊은 요청자는 기다리지 않는다.",
            "correct": true
          },
          {
            "text": "항상 대기한다",
            "why": "wait-die에서 반대이다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "공유락(S)은 다른 S와 호환되고 배타락(X)은 동일 항목의 다른 S/X와 호환되지 않는다. 기본 2PL은 확장 단계에서 락을 획득·승격하고 수축 단계에서는 해제·강등하며 새로운 락을 얻을 수 없다. 마지막 락 획득 시점이 lock point이다. 기본 2PL은 충돌 직렬가능성을 보장하지만 교착상태는 가능하다. Strict 2PL은 X락을 종료까지 유지하고, Rigorous 2PL은 S/X 모두 종료까지 유지한다. 대기 그래프 사이클로 단일 인스턴스 자원 교착을 탐지할 수 있다. Wait-die는 오래된 요청자가 기다리고 젊은 요청자는 중단, wound-wait는 오래된 요청자가 젊은 보유자를 중단시킨다.",
    "example": "예: T1이 X(A), T2가 X(B)를 보유하고 T1은 B, T2는 A를 기다리면 대기 그래프는 T1→T2→T1이다. 일관된 자원 접근 순서로 예방할 수 있다. 2PL의 lock point는 최초 unlock 직전까지의 마지막 성공적 lock 획득이며 commit과 반드시 동일하지 않다.",
    "audit": "감리: 교착 로그, 락 대기시간, 재시도 한계, 트랜잭션 길이 및 일관된 락 순서를 확인한다.",
    "table": [
      [
        "S/S",
        "호환"
      ],
      [
        "S/X",
        "비호환"
      ],
      [
        "X/X",
        "비호환"
      ],
      [
        "확장",
        "락 획득"
      ],
      [
        "수축",
        "락 해제"
      ],
      [
        "낙관적 제어",
        "읽기→검증→쓰기"
      ],
      [
        "타임스탬프 순서",
        "논리 순서에 어긋나는 연산 거부"
      ]
    ]
  },
  {
    "name": "회복·WAL·백업·고가용성",
    "part": "운영",
    "refs": "보완",
    "questions": [
      {
        "q": "Steal과 No-force를 동시에 허용하면 일반적으로 필요한 것은?",
        "options": [
          {
            "text": "REDO만",
            "why": "Steal의 UNDO를 누락했다.",
            "correct": false
          },
          {
            "text": "UNDO만",
            "why": "No-force의 REDO를 누락했다.",
            "correct": false
          },
          {
            "text": "둘 다 불필요",
            "why": "복구 위험이 존재한다.",
            "correct": false
          },
          {
            "text": "UNDO와 REDO",
            "why": "미커밋 기록 취소 및 미반영 커밋 재적용이 필요하다.",
            "correct": true
          }
        ]
      },
      {
        "q": "WAL의 핵심은?",
        "options": [
          {
            "text": "데이터 페이지 먼저 영속화",
            "why": "WAL 원칙 위반이다.",
            "correct": false
          },
          {
            "text": "데이터 페이지 기록 전에 해당 로그 영속화",
            "why": "복구에 필요한 로그를 먼저 보존한다.",
            "correct": true
          },
          {
            "text": "모든 데이터를 매번 전체 백업",
            "why": "WAL의 정의가 아니다.",
            "correct": false
          },
          {
            "text": "로그 없이 커밋",
            "why": "지속성 보장이 어려워진다.",
            "correct": false
          }
        ]
      },
      {
        "q": "허용 데이터 손실 구간의 목표 지표는?",
        "options": [
          {
            "text": "RTO",
            "why": "복구 시간 목표이다.",
            "correct": false
          },
          {
            "text": "MTTR",
            "why": "평균 복구 시간이다.",
            "correct": false
          },
          {
            "text": "RPO",
            "why": "복구 시점 목표이다.",
            "correct": true
          },
          {
            "text": "TPS",
            "why": "초당 트랜잭션 수이다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "WAL은 변경 데이터 페이지가 디스크에 기록되기 전에 해당 로그가 영속화되어야 한다는 원칙이다. 커밋 성공 응답 전 필요한 커밋 로그도 영속화한다(동기 지속성 기준). Steal은 미커밋 페이지 기록을 허용하므로 UNDO가 필요하고 No-force는 커밋 시 모든 변경 페이지의 기록을 강제하지 않아 REDO가 필요하다. ARIES는 Analysis→Redo→Undo를 수행하며 반복 이력 redo 후 미완료 트랜잭션을 취소한다. RPO는 허용 데이터 손실 시점, RTO는 허용 복구 시간이다.",
    "example": "예: 장애 12:00, 복구 가능한 마지막 시점 11:55, 서비스 복구 12:20이면 실제 데이터 손실 구간 5분, 복구 소요 20분이다. RPO/RTO 목표와 비교한다. 복제본도 논리적 삭제를 전파할 수 있으므로 독립 백업이 필요하다.",
    "audit": "감리: 백업 복원 시험, 로그 보존, 복구 목표 달성, 암호화·격리 보관, 장애전환과 원복 증적을 확인한다.",
    "table": [
      [
        "UNDO",
        "미완료 변경 취소"
      ],
      [
        "REDO",
        "필요한 변경 재적용"
      ],
      [
        "Checkpoint",
        "복구 탐색 범위 및 상태 기록"
      ],
      [
        "전체 백업",
        "전체 데이터 복제"
      ],
      [
        "차등 백업",
        "최근 전체 백업 이후 변경"
      ],
      [
        "증분 백업",
        "정해진 직전 백업 기준 이후 변경"
      ],
      [
        "PITR",
        "특정 시점 복구"
      ]
    ]
  },
  {
    "name": "DB 보안·접근제어·데이터 품질",
    "part": "운영",
    "refs": "70",
    "questions": [
      {
        "q": "중앙 정책과 보안 등급에 의한 접근제어는?",
        "options": [
          {
            "text": "RBAC",
            "why": "역할 기반이다.",
            "correct": false
          },
          {
            "text": "DAC",
            "why": "소유자 재량 중심이다.",
            "correct": false
          },
          {
            "text": "MAC",
            "why": "보안 레이블과 허가 등급을 비교한다.",
            "correct": true
          },
          {
            "text": "ABAC",
            "why": "속성 조건 기반이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "업무 역할에 권한을 할당하는 모델은?",
        "options": [
          {
            "text": "RBAC",
            "why": "사용자와 권한 사이에 역할을 둔다.",
            "correct": true
          },
          {
            "text": "RLS",
            "why": "행 단위 접근 제한이다.",
            "correct": false
          },
          {
            "text": "MAC",
            "why": "강제 등급 정책이다.",
            "correct": false
          },
          {
            "text": "DAC",
            "why": "소유자 위임이 핵심이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "5000개 필수 값 중 25개가 누락된 완전성은?",
        "options": [
          {
            "text": "0.5%",
            "why": "누락률이다.",
            "correct": false
          },
          {
            "text": "100%",
            "why": "누락을 반영하지 않았다.",
            "correct": false
          },
          {
            "text": "99.5%",
            "why": "4975/5000×100이다.",
            "correct": true
          },
          {
            "text": "95%",
            "why": "계산 오류이다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "DAC는 소유자의 권한 위임, MAC은 보안 레이블과 중앙 정책, RBAC는 역할에 권한을 부여, ABAC는 주체·객체·환경 속성에 근거한 제어이다. RLS는 행별 정책, 마스킹은 값의 노출을 제한한다. 저장 암호화와 전송 암호화는 위협 범위가 다르며 키 관리가 중요하다. 데이터 품질은 완전성, 정확성, 일관성, 유효성, 적시성 등으로 평가한다. 코드·도메인·용어·표준 단어·데이터 사전의 일관성을 관리한다.",
    "example": "예: 10000개 필수 필드 중 50개 누락이면 필수값 완전성=9950/10000=99.5%. 1000개 검사 대상 중 오류 12개면 오류율=1.2%(검사 단위와 중복 오류 계산 기준 명시). 권한은 업무 역할별 최소화하고 감사로그는 별도 보호한다.",
    "audit": "감리: 권한 매트릭스·정기 검토, 접속기록, 개인정보 노출, 암호화 키 분리, 데이터 표준·품질 진단·개선 결과를 확인한다. 법령·고시의 최신 조문은 별도로 확인한다.",
    "table": [
      [
        "DAC",
        "소유자 재량"
      ],
      [
        "MAC",
        "중앙 강제 정책·등급"
      ],
      [
        "RBAC",
        "역할 권한"
      ],
      [
        "ABAC",
        "속성 조건"
      ],
      [
        "RLS",
        "행별 접근 제한"
      ],
      [
        "품질 규칙",
        "NULL·범위·코드·중복·참조 검증"
      ]
    ]
  },
  {
    "name": "데이터웨어하우스·OLAP·마이닝",
    "part": "분석",
    "refs": "72",
    "questions": [
      {
        "q": "라벨 없이 유사 고객 그룹을 찾는 기법은?",
        "options": [
          {
            "text": "군집",
            "why": "비지도 학습의 대표 기법이다.",
            "correct": true
          },
          {
            "text": "연관 분석",
            "why": "항목 동시 발생 규칙 탐색이다.",
            "correct": false
          },
          {
            "text": "회귀",
            "why": "연속값 예측이다.",
            "correct": false
          },
          {
            "text": "분류",
            "why": "사전 정의 라벨 예측이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "100건 중 A 50, B 40, AB 20의 A→B 신뢰도는?",
        "options": [
          {
            "text": "40%",
            "why": "20/50이다.",
            "correct": true
          },
          {
            "text": "50%",
            "why": "B→A 신뢰도이다.",
            "correct": false
          },
          {
            "text": "20%",
            "why": "지지도이다.",
            "correct": false
          },
          {
            "text": "100%",
            "why": "모든 A가 B를 포함하지 않는다.",
            "correct": false
          }
        ]
      },
      {
        "q": "차원 속성 변경 이력을 새 행으로 보존하는 방식은?",
        "options": [
          {
            "text": "SCD Type 1",
            "why": "기존 값을 덮어쓴다.",
            "correct": false
          },
          {
            "text": "Hash Join",
            "why": "조인 알고리즘이다.",
            "correct": false
          },
          {
            "text": "SCD Type 2",
            "why": "유효기간과 대체키 등을 사용한다.",
            "correct": true
          },
          {
            "text": "Slice",
            "why": "OLAP 조회 연산이다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "DW는 주제지향·통합·시계열·비휘발성 특성을 가진 분석 저장소이다. OLTP는 짧은 거래 중심, OLAP는 다차원 분석 중심이다. 스타 스키마는 사실 테이블과 차원 테이블, 스노우플레이크는 차원을 추가 정규화한다. ETL은 추출→변환→적재, ELT는 추출→적재→변환이다. SCD Type 1은 값 덮어쓰기, Type 2는 이력 행 추가이다. 데이터 마이닝은 분류, 군집, 연관 분석, 회귀, 순차 패턴 탐색 등을 포함한다.",
    "example": "예: 100건 중 A 40건, B 30건, A와 B 동시 20건이면 A→B 지지도=20%, 신뢰도=20/40=50%, 향상도=0.5/0.3≈1.67. 이탈 여부 예측은 분류, 유사 고객군 발견은 군집이다.",
    "audit": "감리: 원천-적재 대사, ETL 오류 재처리, 차원 이력, 집계 정확성, 데이터 계보 및 모델 편향을 검토한다.",
    "table": [
      [
        "Roll-up",
        "상위 집계"
      ],
      [
        "Drill-down",
        "상세 수준"
      ],
      [
        "Slice",
        "한 차원 값 고정"
      ],
      [
        "Dice",
        "여러 조건 부분 큐브"
      ],
      [
        "분류",
        "라벨 예측"
      ],
      [
        "군집",
        "유사 그룹 탐색"
      ],
      [
        "연관",
        "동시 발생 규칙"
      ]
    ]
  },
  {
    "name": "분산 DB·NoSQL·CAP·MapReduce",
    "part": "분석",
    "refs": "73,74",
    "questions": [
      {
        "q": "분할 중 CAP가 제시하는 핵심 선택은?",
        "options": [
          {
            "text": "복제를 제거하면 분할 불가능",
            "why": "네트워크 장애는 여전히 발생한다.",
            "correct": false
          },
          {
            "text": "일관성과 가용성의 동시 보장 불가",
            "why": "네트워크 분할을 전제로 한다.",
            "correct": true
          },
          {
            "text": "ACID 원자성과 지속성 중 선택",
            "why": "CAP와 다른 개념이다.",
            "correct": false
          },
          {
            "text": "모든 정상 시점에도 세 특성 중 항상 두 개만 가능",
            "why": "분할이 핵심 조건이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "MapReduce에서 단어→문서 목록을 만드는 기능은?",
        "options": [
          {
            "text": "역 인덱스",
            "why": "검색 용어별 문서 위치를 저장한다.",
            "correct": true
          },
          {
            "text": "정방향 인덱스",
            "why": "문서에서 용어 방향이다.",
            "correct": false
          },
          {
            "text": "Word count",
            "why": "단어의 횟수를 센다.",
            "correct": false
          },
          {
            "text": "2PC",
            "why": "분산 커밋 프로토콜이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "2PC의 대표적인 한계는?",
        "options": [
          {
            "text": "인덱스 필수",
            "why": "프로토콜과 무관하다.",
            "correct": false
          },
          {
            "text": "항상 원자성 미지원",
            "why": "원자적 커밋이 목적이다.",
            "correct": false
          },
          {
            "text": "모든 복제를 제거",
            "why": "복제 방식이 아니다.",
            "correct": false
          },
          {
            "text": "코디네이터 장애에서 블로킹 가능",
            "why": "준비 완료 참가자가 결정을 기다릴 수 있다.",
            "correct": true
          }
        ]
      }
    ],
    "theory": "분산 DB는 위치·분할·복제 투명성을 제공하려 한다. 수평 샤딩은 행을 분산하고 복제는 데이터를 중복 유지한다. CAP에서 네트워크 분할 발생 시 일관성(선형화 가능성)과 가용성(비장애 노드 요청이 응답함)을 동시에 보장할 수 없다. CP는 일부 요청을 거부할 수 있고 AP는 오래된 값 등 일시 불일치를 허용할 수 있다. CAP의 C와 ACID의 C는 다른 개념이다. 2PC는 준비/결정 두 단계로 분산 원자적 커밋을 지원하지만 코디네이터 장애에서 블로킹할 수 있다. NoSQL은 키-값, 문서, 컬럼 패밀리, 그래프 등으로 구분한다. MapReduce는 Map→Shuffle/Sort→Reduce로 수행한다.",
    "example": "예: 문서 D1=DB SQL, D2=DB AI이면 Map은 (DB,D1),(SQL,D1),(DB,D2),(AI,D2), Shuffle은 단어별 그룹, Reduce는 DB→[D1,D2], SQL→[D1], AI→[D2]를 생성한다. 3복제본에서 R=2,W=2이면 R+W>3으로 읽기/쓰기 쿼럼이 겹치지만 그 자체만으로 선형화 가능성을 완전히 보장하지 않는다.",
    "audit": "감리: 샤드키 편향, 장애전환, 복제 지연, 분할 시 동작, 분산 트랜잭션 보상 및 중복 처리 방안을 검증한다.",
    "table": [
      [
        "샤딩",
        "데이터 분할"
      ],
      [
        "복제",
        "동일 데이터 사본"
      ],
      [
        "CP",
        "분할 중 일관성 우선"
      ],
      [
        "AP",
        "분할 중 가용성 우선"
      ],
      [
        "BASE",
        "기본 가용·유연 상태·최종 일관성"
      ],
      [
        "역 인덱스",
        "단어→문서 목록"
      ],
      [
        "2PC",
        "분산 원자적 커밋"
      ]
    ]
  },
  {
    "name": "정보검색·평가지표·벡터 검색",
    "part": "분석",
    "refs": "71",
    "questions": [
      {
        "q": "상위 8개 중 관련 6개, 전체 관련 12개인 P@8과 Recall@8은?",
        "options": [
          {
            "text": "75%,75%",
            "why": "재현율의 분모는 12이다.",
            "correct": false
          },
          {
            "text": "75%,50%",
            "why": "6/8 및 6/12이다.",
            "correct": true
          },
          {
            "text": "6%,12%",
            "why": "비율 계산이 아니다.",
            "correct": false
          },
          {
            "text": "50%,75%",
            "why": "두 지표를 교환했다.",
            "correct": false
          }
        ]
      },
      {
        "q": "정밀도 0.6, 재현율 0.3의 F1은?",
        "options": [
          {
            "text": "0.4",
            "why": "2×0.6×0.3/0.9이다.",
            "correct": true
          },
          {
            "text": "0.9",
            "why": "두 값의 합이다.",
            "correct": false
          },
          {
            "text": "0.45",
            "why": "산술평균이다.",
            "correct": false
          },
          {
            "text": "0.18",
            "why": "두 값의 곱이다.",
            "correct": false
          }
        ]
      },
      {
        "q": "BM25와 벡터 검색의 구분은?",
        "options": [
          {
            "text": "BM25는 트랜잭션 복구 기법",
            "why": "검색 순위 모델이다.",
            "correct": false
          },
          {
            "text": "HNSW는 관계 무결성 제약",
            "why": "근사 최근접 탐색 구조이다.",
            "correct": false
          },
          {
            "text": "BM25는 어휘 기반, 벡터는 임베딩 유사도 기반",
            "why": "하이브리드로 결합할 수 있다.",
            "correct": true
          },
          {
            "text": "둘 다 항상 정확 일치만 지원",
            "why": "벡터는 의미 유사성 활용이 가능하다.",
            "correct": false
          }
        ]
      }
    ],
    "theory": "정확도(precision)는 검색된 결과 중 관련 문서 비율이며 분류 정확도 accuracy와 구별한다. 재현율(recall)은 전체 관련 문서 중 검색된 관련 문서 비율이다. F1=2PR/(P+R). P@k는 상위 k개 중 관련 문서 비율, AP는 관련 문서가 등장하는 순위에서의 precision을 전체 관련 문서 수로 정규화한 값(평가 정의에 따라 cutoff 처리 명시), MAP는 질의별 AP 평균이다. MRR은 최초 관련 결과의 역순위 평균, nDCG는 순위와 관련도 등급을 반영한다. BM25는 어휘 기반 검색, 벡터 검색은 임베딩 유사도를 활용하고 하이브리드는 두 방식의 결합이다.",
    "example": "예: 전체 관련 문서 10개, 상위 5개 관련 여부 [1,1,1,0,0]이면 P@3=100%, P@4=75%, P@5=60%, Recall@5=30%, F1=40%. 벡터 (1,0)과 (1,1)의 코사인 유사도는 1/√2≈0.707이다.",
    "audit": "감리: 평가 데이터의 대표성, 인덱스 갱신과 원천 동기화, 접근권한 필터, 지연·정확도 균형, 재현 가능한 지표를 검증한다.",
    "table": [
      [
        "Precision",
        "TP/(TP+FP)"
      ],
      [
        "Recall",
        "TP/(TP+FN)"
      ],
      [
        "F1",
        "정밀도·재현율 조화평균"
      ],
      [
        "Cosine",
        "내적/(벡터 노름 곱)"
      ],
      [
        "HNSW",
        "그래프 기반 근사 최근접 탐색"
      ],
      [
        "RRF",
        "순위 역수 기반 융합"
      ]
    ]
  }
]
