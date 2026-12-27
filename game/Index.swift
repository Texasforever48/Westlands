import AppKit

// The printed page, pointer hit tests and keyboard navigation use the same
// columns. Keep camera numbers separate from the three persistent save slots.
enum Destination: Equatable {
    case journey(Region)
    case view(Int)

    static let columns: [[Destination]] = Region.allCases.map { region in
        let local = Vista.local.indices.filter { Vista.local[$0].site == region }
        let distant = Road.stops.indices.filter { $0 / 4 == region.rawValue }
        return [.journey(region)] + local.map { .view($0) }
            + distant.map { .view(Vista.local.count + $0) }
    }
    static let all = columns.flatMap { $0 }

    var title: String {
        switch self {
        case .journey(let site): return site.title
        case .view(let i): return Vista.all[i].title
        }
    }
    var image: String {
        switch self {
        case .journey(let site): return site.meshName
        case .view(let i): return String(format:"View%02d",i+1)
        }
    }
    var column: Int { Self.columns.firstIndex { $0.contains(self) }! }
    var row: Int { Self.columns[column].firstIndex(of:self)! }
    var nearby: Destination { Self.columns[column][1] }
    var distant: Destination { Self.columns[column][5] }
    var nextGroup: Destination {
        switch row {
        case 0: return nearby
        case 1...4: return distant
        default: return Self.columns[column][0]
        }
    }
    func moved(column dx:Int = 0, row dy:Int = 0) -> Destination {
        let n = Self.columns.count
        let group = Self.columns[(column+dx+n)%n]
        return group[(row+dy+group.count)%group.count]
    }
}

extension Pen {
    private var sheetScale: CGFloat { min((w-spine)/940,h/806) }
    private var columnPitch: CGFloat { min(371,((w-spine)/sheetScale-72)/3) }

    private func entryY(_ row:Int) -> CGFloat {
        if row == 0 { return 207 }
        return row <= 4 ? 57-42*CGFloat(row-1) : -162-42*CGFloat(row-5)
    }
    func destinationRect(_ target:Destination) -> NSRect {
        let s=sheetScale
        let x=mapMid+CGFloat(target.column-1)*columnPitch*s
        let y=h/2+entryY(target.row)*s
        let height:CGFloat = target.row==0 ? 146:41.75
        let width=columnPitch-8
        return NSRect(x:x-width*s/2,y:y-height*s/2,width:width*s,height:height*s)
    }
    func destinationAt(_ point:NSPoint) -> Destination? {
        Destination.all.first { destinationRect($0).contains(point) }
    }
    var previewArea:NSRect {
        let s=bindingScale
        return NSRect(x:spine/2-163*s,y:h/2+45*s,width:326*s,height:268*s)
    }
    var visitArea:NSRect {
        let s=bindingScale
        return NSRect(x:spine/2-158*s,y:h/2-313*s,width:316*s,height:61*s)
    }
    var returnArea:NSRect {
        let s=sheetScale
        return NSRect(x:w-183*s,y:h/2-376*s,width:146*s,height:53*s)
    }
    func destinationSheet() {
        let s=sheetScale
        let page=NSRect(x:spine,y:0,width:w-spine,height:h)
        fill(page,vellum)
        mark("paper",mapMid,h/2,page.width,h,1,true)
        mark("Westlands",mapMid,h/2,page.width,h,0.16,true)
        let sepia=pigment(0x684522,0.72)
        for stroke:CGFloat in [12,16]{
            ctx.setLineWidth((stroke==12 ? 1.65:0.72)*s)
            ctx.setStrokeColor(sepia.cgColor)
            ctx.stroke(page.insetBy(dx:stroke*s,dy:stroke*s))
        }
        for x in [spine+14*s,w-14*s] {
            for y in [14*s,h-14*s]{spark(x,y,11*s,umber)}
        }
        place(mapMid,h/2,s){
            let width=write("Destinations",0,341,42,umber,0.5,4,.initial)/2+20
            for side:CGFloat in [-1,1] { penStroke(side*width,342,side*89,cinnabar) }

            func divider(_ title:String,_ y:CGFloat) {
                let span=write(title,0,y,19,cinnabar,0.5,2.35,.title)/2+23
                for sign:CGFloat in [-1,1] {
                    rule(sign*span,y,sign*(columnPitch*1.44),y,sepia,0.79)
                    spark(sign*span,y,5.4,cinnabar)
                }
            }
            divider("Journeys",295)
            divider("Nearby Views",106)
            divider("Far Afield",-119)
            for (column,group) in Destination.columns.enumerated(){
                let x=CGFloat(column-1)*columnPitch
                if case .journey(let site)=group[0] {
                    mark("City"+site.meshName,x,223,132,110)
                    write(site.title,x,154,28,umber,0.5,1.5,.initial,limit:columnPitch-62)
                }
                for (row,target) in group.enumerated() where row>0 {
                    write(target.title,x,entryY(row),22,umber,0.5,0.85,.title,limit:columnPitch-64)
                }
            }
            for sign:CGFloat in [-1,1] {
                let x=sign*columnPitch*0.5
                for (lo,hi) in [(-79,67),(-300,-151)] {
                    rule(x,CGFloat(lo),x,CGFloat(hi),sepia.withAlphaComponent(0.38),0.87)
                }
            }
            write("Click a name or use the arrow keys and Return.",0,-349,17,umber,0.5,1,.title,limit:435)
        }
        write("Esc  Back",returnArea.midX,returnArea.midY,18*s,cinnabar,0.5,s,.title)
    }

    // A single moving red seal announces the selection on the printed page.
    func destinationFocus(){
        let target=game.selection, hit=destinationRect(target)
        let s=sheetScale
        place(hit.midX,hit.midY,s){
            if case .journey=target {
                seal(59,34,16)
                for side:CGFloat in [-1,1] { penStroke(side*12,-73,side*67,cinnabar) }
            }else{
                seal(-columnPitch/2+17,0,10.8)
                rule(-columnPitch*0.29,-18,columnPitch*0.29,-18,cinnabar,1.2)
            }
        }
        place(spine/2,h/2,bindingScale){
            let label:String, mode:String
            switch target {
            case .journey(let site):
                write("The Traveller’s Journal",0,343,21,gilt,0.5,1.4,.title)
                let stage=game.cleared(site)
                write(site.title,0,-24,41,ivory,0.5,2.2,.initial,limit:352)
                write(game.english ? site.captionInk.uppercased():site.caption,0,-69,16,gilt,0.5,4.3,.caps)
                write(site.chapterNote,0,-116,20,vellum,0.5,0.55,.text,limit:342)
                write(site.story,0,-177,21,gilt,0.5,1,.title,limit:329)
                milestones(0,-213,stage)
                label=site==game.region ? "Continue":stage>0 ? "Return":"Travel"
                mode="Walking route"
            case .view(let i):
                let view=Vista.all[i]
                write("The Atlas",0,343,23,gilt,0.5,1.7,.title)
                write(view.title,0,-24,36,ivory,0.5,1.5,.initial,limit:348)
                write(view.country,0,-69,21,gilt,0.5,1.1,game.english ? .italic:.title,limit:336)
                caption(view.note)
                write(String(format:"%02d    /    %02d",i+1,Vista.all.count),0,-214,16.5,gilt,0.5,1.6,.caps)
                label="Visit"
                mode="Scenic view"
            }
            place(0,168){
                ctx.saveGState()
                lancet(151,131).addClip()
                mark(target.image,0,0,304,264,1,true)
                ctx.restoreGState()
                for edge:CGFloat in [0,4,9] {
                    let border=lancet(151+edge,131+edge)
                    (edge==4 ? dimGold:gilt).setStroke()
                    border.lineWidth=edge==9 ? 1.7:0.93
                    border.stroke()
                }
                spark(0,142,13,ivory,0.62)
            }
            blossom(0,23,263)
            let offset=write(label,0,-282,25,ivory,0.5,1.7,.title,limit:166)/2+18
            for d:CGFloat in [-1,1]{penStroke(offset*d,-282,64*d,gilt)}
            write(target==game.currentDestination ? "You are here":mode,0,-343,17,gilt,0.5,0.5,.title)
        }
    }

    private func caption(_ message:String){
        let paragraph=NSMutableParagraphStyle()
        paragraph.alignment = .center
        paragraph.lineSpacing=2.5
        let attributes:[NSAttributedString.Key:Any]=[
            .font:Letter.text.font(20,english:game.english),.foregroundColor:vellum,.paragraphStyle:paragraph
        ]
        let text=game.language.text(message) as NSString
        let options:NSString.DrawingOptions=[.usesLineFragmentOrigin,.usesFontLeading]
        let box=text.boundingRect(with:NSSize(width:340,height:96),options:options,attributes:attributes)
        text.draw(with:NSRect(x:-170,y:-141-ceil(box.height)/2,width:340,height:ceil(box.height)),
                  options:options,attributes:attributes)
    }
}
